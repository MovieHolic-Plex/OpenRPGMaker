#!/usr/bin/env python3
"""Worker W08 — `beodeul-ogv2-v5` Carbon Medium 1-Pass Pixel Craftsmanship.

Assigned 5 Sprites (Pack L Enclosures/Escort Wagon + Pack M elven_journey Deep Props):
1. `bd-v5-iron-cemetery-fence` (`3x2` = `48x32`px, `1f` static, land)
   Gothic Sanctuary / Graveyard Wrought-Iron & Stone Fence (`x=0..47, y=6..29`):
   coursed ashlar curb wall, twin carved stone piers with Gothic lancet niches &
   finial caps, 9 wrought-iron spear-tipped vertical bars with transparent air
   gaps, double horizontal rails, and C-scroll ironwork.
2. `bd-v5-stone-balustrade-ew` (`3x1` = `48x16`px, `1f` static, land)
   Classical Elven / Palace White-Marble Balustrade (`x=0..47, y=1..15`):
   sunlit 3/4 marble handrail, 7 turned vase-shaped stone balusters with crisp
   transparent air gaps, end newel dies, and molded stone base plinth.
3. `bd-v5-escort-wagon-camp` (`4x2` = `64x32`px, `8f`, land)
   Mercenary Escort Merchant Caravan Wagon (*변경 용병과 잿빛 마녀* 호위의뢰 마차):
   heavy 4-wheeled iron-bound timber freight wagon loaded with oak casks, roped
   grain sacks, iron-strapped strongbox, two bossed mercenary roundshields on
   the side rail, and an 8-frame swaying warm brass storm-lantern.
4. `bd-v5-sleeping-stone-demon` (`2x3` = `32x48`px, `12f`, land)
   elven_journey Petrified Sealed Greater Demon (*봉인된 고대 마족 석상*, elder_demon motif):
   moss-draped boulder outcrop cradling a looming petrified horned demon statue
   with sweeping curved stone horns (`x=3..28, y=4..18`), weathered robe folds,
   vines, and hairline chest/brow seal cracks leaking 12-frame dark-violet &
   golden-amber miasma sparks.
5. `bd-v5-ring-lotus-shrine` (`2x2` = `32x32`px, `12f`, land)
   elven_journey Mirrored-Lotus (*거울연꽃 / 鏡蓮華*) Sanctuary Basin:
   carved octagonal white-marble pedestal basin with gold filigree rim and blue
   moonflowers at the foot, mirror-still sapphire water, and a sculpted silver-
   crystal Mirrored Lotus reflecting 12-frame twinkling starlight ripples.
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
# 1. bd-v5-iron-cemetery-fence (3x2 = 48x32px, 1 frame static)
# ==============================================================================


def _draw_gothic_pier(cv: Canvas, x0: int, seed: int) -> None:
    """Sculpt a 7px-wide (`x0..x0+6`) carved Gothic ashlar pier (`y=6..29`)."""
    # Finial cap (`y=6..8`) centered at `x0 + 3`
    cx = x0 + 3
    cv.px(cx, 6, rc("stone", 6))
    cv.px(cx - 1, 7, rc("stone", 6))
    cv.px(cx, 7, rc("stone", 4))
    cv.px(cx + 1, 7, rc("ibushi", 2))
    cv.px(cx - 2, 8, rc("stone", 1))
    cv.px(cx - 1, 8, rc("stone", 5))
    cv.px(cx, 8, rc("stone", 4))
    cv.px(cx + 1, 8, rc("ibushi", 3))
    cv.px(cx + 2, 8, rc("stone", 0))

    # Projecting molded capital cornice (`x0..x0+6, y=9..11`)
    cv.hline(x0, x0 + 6, 9, rc("stone", 1))
    cv.hline(x0 + 1, x0 + 4, 9, rc("stone", 6))
    cv.px(x0 + 5, 9, rc("stone", 4))
    cv.px(x0, 10, rc("stone", 0))
    cv.hline(x0 + 1, x0 + 3, 10, rc("stone", 6))
    cv.hline(x0 + 4, x0 + 5, 10, rc("stone", 4))
    cv.px(x0 + 6, 10, rc("stone", 0))
    cv.px(x0, 11, rc("stone", 0))
    cv.hline(x0 + 1, x0 + 5, 11, rc("ibushi", 2))
    cv.px(x0 + 1, 11, rc("stone", 3))
    cv.px(x0 + 6, 11, rc("stone", 0))

    # Carved pier shaft (`x0+1..x0+5, y=12..24`) with Gothic sunken lancet panel
    for y in range(12, 25):
        course = (y - 12) // 4
        h = hash2d(x0, course, seed)
        cv.px(x0 + 1, y, rc("stone", 0))
        cv.px(x0 + 5, y, rc("stone", 0))
        # Sunlit left shaft pilaster
        left_idx = 5 if (y - 12) % 4 != 3 else 3
        cv.px(x0 + 2, y, rc("stone", left_idx))
        # Shaded right shaft pilaster
        right_idx = 3 if (y - 12) % 4 != 3 else 2
        cv.px(x0 + 4, y, rc("ibushi", right_idx))
        # Center Gothic recessed lancet niche (`y=14..22`)
        if y == 12:
            cv.px(x0 + 3, y, rc("stone", 3))
        elif y == 13:
            cv.px(x0 + 3, y, rc("ibushi", 1))
        elif 14 <= y <= 22:
            cv.px(x0 + 3, y, rc("ibushi", 1 if y < 19 else 2))
            if y == 14:
                cv.px(x0 + 2, y, rc("stone", 4))
        elif y == 23:
            cv.px(x0 + 3, y, rc("stone", 5))
        else:
            cv.px(x0 + 3, y, rc("stone", 3 + (h & 1)))

    # Projecting pier base plinth (`x0..x0+6, y=25..29`)
    cv.px(x0, 25, rc("stone", 1))
    cv.hline(x0 + 1, x0 + 4, 25, rc("stone", 5))
    cv.px(x0 + 5, 25, rc("stone", 3))
    cv.px(x0 + 6, 25, rc("stone", 0))
    for y in range(26, 29):
        cv.px(x0, y, rc("stone", 0))
        cv.px(x0 + 1, y, rc("stone", 4 if y < 28 else 3))
        cv.px(x0 + 2, y, rc("stone", 4))
        cv.px(x0 + 3, y, rc("stone", 3))
        cv.px(x0 + 4, y, rc("ibushi", 3))
        cv.px(x0 + 5, y, rc("ibushi", 2))
        cv.px(x0 + 6, y, rc("stone", 0))
    cv.hline(x0, x0 + 6, 29, rc("stone", 0))

    # Subtle weathered moss creeping up pier plinth
    cv.px(x0 + 1, 28, rc("moss", 2))
    cv.px(x0 + 2, 28, rc("moss", 3))
    cv.px(x0 + 5, 27, rc("moss", 1))
    if seed % 2 == 0:
        cv.px(x0 + 2, 27, rc("moss", 4))
        cv.px(x0 + 4, 11, rc("moss", 2))
    else:
        cv.px(x0 + 4, 28, rc("moss", 2))
        cv.px(x0 + 2, 11, rc("moss", 3))


def build_iron_cemetery_fence() -> list[Canvas]:
    """`bd-v5-iron-cemetery-fence` (`48x32`px, 1f): Gothic stone & wrought-iron fence."""
    cv = Canvas(48, 32)

    # 1. Grounded contact shadow (`y=30`, clean non-comb grounded shadow strip)
    for x in range(0, 48):
        cv.px(x, 30, rc("ink", 0) if (1 <= x <= 7 or 40 <= x <= 46) else rc("pavement", 1))

    # 2. Low coursed ashlar curb wall (`x=0..47, y=23..29`)
    # 3/4 sunlit stone coping slab (`y=23..24`)
    for x in range(0, 48):
        joint = (x % 8 == 0)
        cv.px(x, 23, rc("stone", 2 if joint else 6))
        cv.px(x, 24, rc("stone", 1 if joint else 4))
    # Coursed stone curb masonry (`y=25..28`)
    fill_ashlar(
        cv,
        0,
        25,
        47,
        29,
        ramp="stone",
        base=3,
        course_h=3,
        block_w=7,
        seed=801,
        contour=False,
    )
    # Top shadow under coping lip and grounded bottom contour
    for x in range(0, 48):
        if x % 7 != 0:
            cv.px(x, 25, rc("ibushi", 1))
        cv.px(x, 29, rc("stone", 0))
    cv.px(0, 23, rc("stone", 5))
    cv.px(47, 23, rc("stone", 4))
    scatter_moss(cv, 8, 26, 39, 28, density=5, seed=803, ramp="moss")

    # 3. Side iron connector rails (`x=0` and `x=47`) for seamless multi-tile fencing
    for sx in (0, 47):
        cv.px(sx, 11, rc("steel", 3))
        cv.px(sx, 14, rc("kuro", 1))
        cv.px(sx, 20, rc("kuro", 1))

    # 4. Wrought-iron horizontal rails (`x=8..39`) with transparent gaps preserved!
    # Upper double rail (`y=11` & `y=14`) + lower rail (`y=20`) leaving `y=15..19` & `y=21..22` open
    for x in range(8, 40):
        cv.px(x, 11, rc("steel", 3) if (x % 4 == 1) else rc("kuro", 1))
        cv.px(x, 14, rc("kuro", 1 if (x % 3 != 0) else 0))
        cv.px(x, 20, rc("steel", 2) if (x % 4 == 1) else rc("kuro", 0))

    # Delicate open C-scroll / quatrefoil ironwork in frieze (`y=12..13`) with transparent holes
    scroll_cols = [10, 14, 18, 22, 25, 29, 33, 37]
    for sx in scroll_cols:
        cv.px(sx, 12, rc("kuro", 1))
        cv.px(sx, 13, rc("kuro", 0))

    # 5. Nine wrought-iron vertical spear-tipped bars (`x=8..39`, crisp transparent gaps between all 9!)
    bar_xs = [9, 12, 16, 20, 24, 27, 31, 35, 38]
    for idx, bx in enumerate(bar_xs):
        is_tall = (idx % 2 == 0)
        is_center = (idx == 4)
        top_y = 6 if is_center else (7 if is_tall else 8)

        # Vertical forged iron bar shaft (`top_y+2 .. 22`)
        for y in range(top_y + 2, 23):
            if y in (11, 14, 20):
                cv.px(bx, y, rc("steel", 5 if is_tall else 4))
            elif y < 14:
                cv.px(bx, y, rc("kuro", 2) if (y % 2 == 0) else rc("kuro", 0))
            else:
                cv.px(bx, y, rc("kuro", 1) if (y % 3 == 0) else rc("kuro", 0))

        # Iron base shoe socket anchored into stone coping (`y=22..23`)
        cv.px(bx, 22, rc("kuro", 0))
        cv.px(bx, 23, rc("kuro", 1))

        # Forged Gothic fleur-de-lis spearhead (`top_y .. top_y+2`)
        cv.px(bx, top_y, rc("steel", 5 if is_center else 4))
        cv.px(bx, top_y + 1, rc("steel", 3))
        cv.px(bx - 1, top_y + 2, rc("steel", 3))
        cv.px(bx, top_y + 2, rc("kuro", 1))
        cv.px(bx + 1, top_y + 2, rc("kuro", 0))
        if is_center:
            cv.px(bx, top_y, rc("yellow", 5))
            cv.px(bx, top_y + 1, rc("yellow", 3))

    # 6. Twin carved Gothic stone piers (`x=1..7` and `x=40..46, y=6..29`)
    _draw_gothic_pier(cv, 1, seed=811)
    _draw_gothic_pier(cv, 40, seed=823)

    return [cv]


# ==============================================================================
# 2. bd-v5-stone-balustrade-ew (3x1 = 48x16px, 1 frame static)
# ==============================================================================


def _draw_vase_baluster(cv: Canvas, cx: int, is_center: bool = False) -> None:
    """Sculpt a 3px-wide classical turned white-marble vase baluster (`y=6..12`)."""
    # y=6: Top abacus capital tucked in shadow beneath handrail
    cv.px(cx - 1, 6, rc("coolwhite", 2))
    cv.px(cx, 6, rc("coolwhite", 1))
    cv.px(cx + 1, 6, rc("coolwhite", 0))

    # y=7: Slender turned neck (1px wide -> widens air gaps so vase curve reads at 1x!)
    cv.px(cx, 7, rc("white", 5 if is_center else 4))
    if is_center:
        cv.px(cx + 1, 7, rc("coolwhite", 0))

    # y=8: Upper shoulder flare
    cv.px(cx - 1, 8, rc("white", 5))
    cv.px(cx, 8, rc("white", 4))
    cv.px(cx + 1, 8, rc("coolwhite", 0))

    # y=9..10: Turned bulbous vase belly with top-left specular sheen & crisp shaded right contour
    cv.px(cx - 1, 9, rc("white", 6))
    cv.px(cx, 9, rc("white", 5))
    cv.px(cx + 1, 9, rc("coolwhite", 1 if is_center else 0))
    if is_center:
        cv.px(cx + 2, 9, rc("coolwhite", 0))

    cv.px(cx - 1, 10, rc("white", 4))
    cv.px(cx, 10, rc("coolwhite", 3))
    cv.px(cx + 1, 10, rc("coolwhite", 0))
    if is_center:
        cv.px(cx + 2, 10, rc("coolwhite", 0))

    # y=11: Slender lower ankle
    cv.px(cx, 11, rc("coolwhite", 2))
    if is_center:
        cv.px(cx + 1, 11, rc("coolwhite", 0))

    # y=12: Molded torus foot sitting on plinth
    cv.px(cx - 1, 12, rc("white", 4))
    cv.px(cx, 12, rc("coolwhite", 2))
    cv.px(cx + 1, 12, rc("coolwhite", 0))
    if is_center:
        cv.px(cx + 2, 12, rc("coolwhite", 0))


def build_stone_balustrade_ew() -> list[Canvas]:
    """`bd-v5-stone-balustrade-ew` (`48x16`px, 1f): Elven white-marble balustrade."""
    cv = Canvas(48, 16)

    # 1. End pedestal half-dies (`x=0..2` and `x=45..47`, `y=1..15`) for clean tiling & framing
    for x0, x1, is_left in ((0, 2, True), (45, 47, False)):
        for y in range(6, 13):
            for x in range(x0, x1 + 1):
                if (is_left and x == 2) or (not is_left and x == 45):
                    cv.px(x, y, rc("coolwhite", 0))
                elif y == 6:
                    cv.px(x, y, rc("coolwhite", 1))
                elif y in (9, 10) and ((is_left and x == 0) or (not is_left and x == 47)):
                    cv.px(x, y, rc("yellow", 4 if y == 9 else 3))
                else:
                    cv.px(x, y, rc("white", 5 if is_left else 4))

    # 2. Seven turned vase-shaped white-marble balusters (`y=6..12`) with crisp 2-3px air gaps!
    baluster_specs = [
        (6, False),
        (12, False),
        (18, False),
        (23, True),
        (29, False),
        (35, False),
        (41, False),
    ]
    for cx, is_center in baluster_specs:
        _draw_vase_baluster(cv, cx, is_center=is_center)

    # 3. Wide 3/4 Sunlit White-Marble Top Handrail (`x=0..47, y=1..5`)
    for x in range(0, 48):
        slab_joint = (x in (15, 32))
        vein = ((hash2d(x // 2, 1, 839) % 7) == 0)
        cv.px(x, 1, rc("coolwhite", 0 if not slab_joint else 1))
        if slab_joint:
            cv.px(x, 2, rc("coolwhite", 3))
            cv.px(x, 3, rc("coolwhite", 4))
        else:
            cv.px(x, 2, rc("white", 6 if (x % 5 != 0) else 5))
            cv.px(x, 3, rc("coolwhite", 4) if vein else rc("white", 5))
        if x in (1, 23, 24, 46):
            cv.px(x, 4, rc("yellow", 4))
        elif slab_joint:
            cv.px(x, 4, rc("coolwhite", 3))
        else:
            cv.px(x, 4, rc("white", 6 if x < 34 else 5))
        cv.px(x, 5, rc("coolwhite", 0 if (x % 5 != 0) else 1))

    # Projecting abacus caps on end dies (`x=0..3` and `x=44..47`)
    cv.px(3, 2, rc("white", 6))
    cv.px(3, 3, rc("white", 5))
    cv.px(3, 5, rc("coolwhite", 0))
    cv.px(44, 2, rc("white", 5))
    cv.px(44, 3, rc("coolwhite", 4))
    cv.px(44, 5, rc("coolwhite", 0))

    # 4. Molded White-Marble Base Plinth (`x=0..47, y=13..15`)
    for x in range(0, 48):
        joint = (x in (16, 31))
        # y=13: 3/4 sunlit plinth top ledge (catching daylight in the open gaps between balusters!)
        under_baluster = cv.get(x, 12)[3] != 0
        if joint:
            cv.px(x, 13, rc("coolwhite", 2))
        elif under_baluster:
            cv.px(x, 13, rc("coolwhite", 3))
        else:
            cv.px(x, 13, rc("white", 6 if x < 36 else 5))
        # y=14: Vertical carved plinth front face
        if joint:
            cv.px(x, 14, rc("coolwhite", 1))
        else:
            cv.px(x, 14, rc("white", 4) if (x % 7 < 4) else rc("coolwhite", 3))
        # y=15: Grounded marble base contour (`coolwhite[0]` / `stone[0]`)
        cv.px(x, 15, rc("coolwhite", 0) if (x % 4 != 0) else rc("stone", 0))

    return [cv]


# ==============================================================================
# 3. bd-v5-escort-wagon-camp (4x2 = 64x32px, 8 frames)
# ==============================================================================


def _draw_wagon_wheel(cv: Canvas, cx: int, cy: int, radius: float = 5.2) -> None:
    """Sculpt a spoked iron-tyred heavy timber caravan wheel anchored to Gold v4 style."""
    r_out2 = radius * radius
    r_tyre2 = (radius - 1.05) ** 2
    r_felloe2 = (radius - 2.15) ** 2
    for y in range(int(cy - radius - 1), int(cy + radius + 2)):
        for x in range(int(cx - radius - 1), int(cx + radius + 2)):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 > r_out2:
                continue
            sunlit = (dx + dy) < 0
            if d2 >= r_tyre2:
                # Forged iron outer tyre
                if dy >= radius - 1.4:
                    cv.px(x, y, rc("kuro", 0))
                elif sunlit:
                    cv.px(x, y, rc("steel", 5 if dy < -2 else 4))
                else:
                    cv.px(x, y, rc("steel", 2 if dy < 2 else 1))
            elif d2 >= r_felloe2:
                # Carved oak felloe ring
                cv.px(x, y, rc("wood", 5 if sunlit else 3))
            else:
                # Dark shadow gap behind spokes, then radial spokes
                on_hv = (abs(dx) == 0 or abs(dy) == 0)
                on_diag = (abs(abs(dx) - abs(dy)) <= 0)
                if on_hv or on_diag:
                    cv.px(x, y, rc("wood", 5 if sunlit else 3))
                else:
                    cv.px(x, y, rc("ink", 0) if dy > 0 else rc("darkwood", 1))

    # Gleaming brass & iron wheel hub
    cv.disc(cx, cy, 1.5, rc("wood", 1))
    cv.px(cx - 1, cy - 1, rc("yellow", 5))
    cv.px(cx, cy - 1, rc("yellow", 4))
    cv.px(cx - 1, cy, rc("yellow", 4))
    cv.px(cx, cy, rc("yellow", 5))
    cv.px(cx + 1, cy, rc("yellow", 2))
    cv.px(cx, cy + 1, rc("yellow", 1))


def _draw_mercenary_shield(cv: Canvas, cx: int, cy: int, variant: int) -> None:
    """Sculpt a 3/4 bossed mercenary roundshield (`r=3.8`) hung on the wagon rail."""
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 > 14.5:
                continue
            x, y = cx + dx, cy + dy
            sunlit = (dx + dy) <= -1
            if d2 >= 9.2:
                # Forged steel shield rim (with dark steel contour at bottom-right)
                if dx + dy >= 4:
                    cv.px(x, y, rc("kuro", 0))
                elif sunlit:
                    cv.px(x, y, rc("steel", 5))
                else:
                    cv.px(x, y, rc("steel", 2))
            else:
                # Heraldic painted field
                if variant == 0:
                    # Crimson & navy quartered mercenary guild shield
                    q = (dx >= 0) ^ (dy >= 0)
                    if q:
                        cv.px(x, y, rc("red", 4 if sunlit else 2))
                    else:
                        cv.px(x, y, rc("navy", 4 if sunlit else 2))
                else:
                    # Seasoned oak & iron cross-braced targe shield
                    if dx == 0 or dy == 0:
                        cv.px(x, y, rc("steel", 4 if sunlit else 2))
                    else:
                        cv.px(x, y, rc("cedar", 5 if sunlit else 3))

    # Central raised brass umbo boss
    cv.px(cx, cy, rc("yellow", 5))
    cv.px(cx - 1, cy, rc("yellow", 4))
    cv.px(cx, cy - 1, rc("white", 6))
    cv.px(cx + 1, cy + 1, rc("yellow", 1))


def _build_escort_wagon_base() -> Canvas:
    """Stationary 64x32 base of the Mercenary Escort Merchant Caravan Wagon."""
    cv = Canvas(64, 32)

    # 1. Grounded contact shadow under chassis, wheels & front hitch shafts
    draw_ground_shadow(cv, 27.5, 28.0, 23.5, 2.8)
    draw_ground_shadow(cv, 54.0, 27.5, 6.0, 1.8)

    # 2. Far-side wheels peeking 2px lower/behind axle for true 4-wheeled depth
    for fcx in (18, 43):
        cv.disc(fcx, 23, 4.2, rc("darkwood", 0))
        cv.disc(fcx, 23, 3.2, rc("steel", 1))
        cv.disc(fcx, 23, 2.0, rc("ink", 0))

    # 3. Heavy timber undercarriage & axle beam (`x=10..48, y=21..24`)
    cv.rect(11, 21, 47, 23, rc("darkwood", 1))
    cv.hline(11, 47, 24, rc("darkwood", 0))

    # 4. Rear tailgate cargo rack (`x=3..6, y=13..20`) — strapped bedroll & spare rope coil
    cv.rect(3, 13, 6, 20, rc("darkwood", 1))
    cv.rect(4, 14, 5, 19, rc("straw", 4))
    cv.px(4, 14, rc("straw", 5))
    cv.hline(3, 6, 16, rc("cha", 2))
    cv.hline(3, 6, 18, rc("cha", 2))

    # 5. Loaded Cargo on the 3/4 Open Freight Bed (`x=6..43, y=4..15`)
    # Dark interior bed recess behind/between cargo items
    cv.rect(6, 8, 43, 15, rc("darkwood", 1))

    # (A) Rear Twin Oak Wine/Supply Casks (`x=7..17, y=6..14`)
    for bx, by in ((7, 7), (12, 6)):
        cv.ellipse(bx + 2.5, by + 3.5, 3.2, 4.0, rc("wood", 1))
        cv.ellipse(bx + 2.5, by + 3.5, 2.4, 3.2, rc("wood", 4))
        cv.hline(bx + 1, bx + 4, by + 1, rc("cedar", 5))
        cv.hline(bx + 1, bx + 4, by + 2, rc("wood", 5))
        # Iron barrel hoops
        cv.hline(bx + 1, bx + 4, by + 3, rc("steel", 3))
        cv.hline(bx + 1, bx + 4, by + 5, rc("steel", 2))
        cv.px(bx + 2, by + 3, rc("steel", 5))

    # (B) Plump Roped Grain & Provision Sacks + Rolled Mercenary Oilcloth Tarp (`x=17..30, y=5..14`)
    # Rolled emerald/teal mercenary oilcloth tarp strapped behind sacks (`x=18..29, y=5..8`)
    cv.rect(18, 5, 29, 8, rc("midori", 1))
    cv.hline(19, 28, 5, rc("midori", 5))
    cv.hline(19, 28, 6, rc("midori", 4))
    cv.vline(21, 5, 8, rc("cha", 2))
    cv.vline(26, 5, 8, rc("cha", 2))

    # Three distinct separated grain sacks in front (`x=17..29, y=7..14`)
    sack_defs = [
        (19.5, 10.5, 2.7, 3.2, "straw"),
        (27.0, 10.5, 2.7, 3.2, "straw"),
        (23.2, 10.0, 2.9, 3.6, "cream"),
    ]
    for scx, scy, srx, sry, sramp in sack_defs:
        cv.ellipse(scx, scy, srx + 0.75, sry + 0.65, rc(sramp, 0))
        for y in range(int(scy - sry), int(scy + sry) + 1):
            for x in range(int(scx - srx), int(scx + srx) + 1):
                if ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2 <= 1.0:
                    sun = (x - scx) * 0.65 + (y - scy) * 0.75
                    idx = 5 if sun < -1.0 else (4 if sun < 0.7 else 2)
                    cv.px(x, y, rc(sramp, idx))
        ny = int(round(scy - sry))
        nx = int(round(scx))
        cv.px(nx - 1, ny - 1, rc(sramp, 5))
        cv.px(nx + 1, ny - 1, rc(sramp, 3))
        cv.px(nx, ny, rc("red", 3))
        cv.px(nx - 1, ny, rc("cha", 3))
    # Horizontal cargo tie-down rope binding all sacks & casks (`y=11..12`)
    cv.hline(8, 29, 12, rc("cha", 2))
    for rx in (10, 15, 20, 24, 28):
        cv.px(rx, 11, rc("straw", 4))

    # (C) Iron-Strapped Treasure Strongbox (`x=30..41, y=6..14`)
    # 3/4 top lid (`y=6..8`) + vertical chest front (`y=9..14`)
    cv.rect(30, 6, 41, 14, rc("kuro", 0))
    cv.rect(31, 7, 40, 8, rc("darkwood", 5))
    cv.hline(31, 39, 7, rc("cedar", 4))
    cv.rect(31, 9, 40, 13, rc("darkwood", 3))
    # Forged iron corner brackets & vertical chest straps
    for sx in (31, 35, 36, 40):
        cv.vline(sx, 6, 13, rc("steel", 3 if sx in (31, 35) else 2))
        cv.px(sx, 7, rc("steel", 5))
    cv.hline(31, 40, 9, rc("steel", 4))
    # Gleaming brass lockplate & padlock on strongbox face
    cv.rect(35, 9, 36, 11, rc("yellow", 4))
    cv.px(35, 9, rc("yellow", 5))
    cv.px(36, 11, rc("yellow", 2))

    # (D) Raised Front Driver's Box, Cushion, Leaning Halberd & Draft Shafts (`x=42..60`)
    # Mercenary halberd/spear strapped upright behind driver's post (`x=42..43, y=3..14`)
    cv.vline(43, 5, 14, rc("wood", 4))
    cv.px(43, 3, rc("white", 6))
    cv.px(43, 4, rc("steel", 5))
    cv.px(42, 4, rc("steel", 6))
    cv.px(44, 5, rc("steel", 3))

    # Driver's bench box (`x=42..50, y=9..17`) + crimson quilted seat pad
    cv.rect(42, 9, 49, 11, rc("red", 1))
    cv.hline(43, 48, 9, rc("red", 4))
    cv.hline(43, 48, 10, rc("red", 3))
    fill_wood_planks(cv, 42, 11, 50, 17, ramp="wood", base=4, plank_size=3, seed=851, contour=True)
    # Brass-bound strongbox/lantern-oil crate on footboard (`x=48..52, y=13..17`)
    cv.rect(48, 13, 52, 17, rc("straw", 1))
    cv.rect(49, 14, 51, 16, rc("straw", 4))
    cv.px(50, 15, rc("red", 3))
    # Driver's projecting footboard (`x=47..54, y=17..19`)
    cv.rect(47, 17, 54, 19, rc("wood", 0))
    cv.hline(48, 53, 18, rc("cedar", 5))

    # Twin heavy wooden draft shafts extending forward-right (`x=50..60, y=20..25`)
    cv.line(50, 20, 58, 23, rc("darkwood", 2))
    cv.line(50, 21, 58, 24, rc("wood", 4))
    cv.line(49, 22, 59, 25, rc("wood", 5))
    cv.line(49, 23, 59, 26, rc("wood", 1))
    # Forged iron hitch crossbar & ring at shaft tip (`x=58..60, y=23..26`)
    cv.px(59, 24, rc("steel", 4))
    cv.px(60, 25, rc("steel", 5))
    cv.px(60, 26, rc("kuro", 1))

    # 6. Heavy Iron-Bound Timber Wagon Sideboard Body (`x=5..49, y=14..22`)
    fill_wood_planks(cv, 5, 14, 49, 22, ramp="wood", base=4, plank_size=3, seed=857, contour=True)
    # Bright 3/4 top rail lip (`y=14..15`)
    cv.hline(6, 48, 14, rc("wood", 1))
    cv.hline(6, 48, 15, rc("cedar", 5))
    # Forged iron vertical side straps & rivets (`kuro`/`steel`)
    for ix in (6, 12, 22, 27, 38, 44, 48):
        cv.vline(ix, 14, 22, rc("kuro", 1))
        cv.px(ix, 15, rc("steel", 4))
        cv.px(ix, 18, rc("steel", 3))
        cv.px(ix, 21, rc("steel", 3))
    # Corner iron brackets
    cv.vline(5, 14, 22, rc("kuro", 0))

    # 7. Two Mercenary Roundshields Hung Along the Side Rail (`cx=16, 32`, `cy=17`)
    _draw_mercenary_shield(cv, 16, 17, variant=0)
    _draw_mercenary_shield(cv, 32, 17, variant=1)

    # 8. Near-Side Pair of Spoked Iron-Bound Caravan Wheels (`cx=15, 40`, `cy=24`)
    _draw_wagon_wheel(cv, 15, 24, radius=5.2)
    _draw_wagon_wheel(cv, 40, 24, radius=5.2)

    # 9. Stationary Wrought-Iron Gooseneck Lantern Bracket on Front Post (`x=49..56, y=6..11`)
    cv.vline(49, 7, 13, rc("kuro", 1))
    cv.px(50, 7, rc("steel", 4))
    cv.hline(50, 54, 6, rc("steel", 4))
    cv.hline(51, 55, 7, rc("kuro", 1))
    cv.px(55, 6, rc("steel", 5))
    cv.px(56, 7, rc("steel", 3))
    cv.px(56, 8, rc("kuro", 2))

    return cv


def build_escort_wagon_camp() -> list[Canvas]:
    """`bd-v5-escort-wagon-camp` (`64x32`px, 8f): Mercenary Escort Caravan Wagon."""
    base = _build_escort_wagon_base()
    frames: list[Canvas] = []

    # 8-frame gentle pendulum sway & warm flame pulse for the front brass storm-lantern
    sway_dx = [0, 1, 1, 1, 0, -1, -1, -1]
    glow_boost = [0, 1, 2, 1, 0, 1, 2, 1]

    for f in range(8):
        cv = base.clone()
        dx = sway_dx[f]
        boost = glow_boost[f]
        lx = 56 + dx
        ly = 11

        # Chain link from bracket tip `(56, 8)` to lantern cap `(lx, 9)`
        cv.px(56 + (dx // 2), 9, rc("steel", 3))

        # Brass storm-lantern hood (`y=9..10`), glass cage (`y=11..13`), bottom finial (`y=14..15`)
        cv.hline(lx - 1, lx + 1, 9, rc("yellow", 3))
        cv.px(lx, 9, rc("yellow", 5))
        cv.hline(lx - 2, lx + 2, 10, rc("orange", 2))
        cv.hline(lx - 1, lx + 1, 10, rc("yellow", 4))

        # Glowing lantern glass cage
        for gy in range(11, 14):
            cv.px(lx - 2, gy, rc("orange", 2 if gy > 11 else 3))
            cv.px(lx + 2, gy, rc("orange", 1 if gy > 11 else 2))
            for gx in range(lx - 1, lx + 2):
                if gx == lx and gy == 12:
                    cv.px(gx, gy, rc("white", 6) if boost >= 1 else rc("yellow", 5))
                elif gx == lx or gy == 12:
                    cv.px(gx, gy, rc("yellow", 5 if boost >= 1 else 4))
                else:
                    cv.px(gx, gy, rc("orange", 4 if boost == 0 else 5))

        # Brass lantern bottom pan & drop finial
        cv.hline(lx - 1, lx + 1, 14, rc("yellow", 2))
        cv.px(lx, 14, rc("yellow", 4))
        cv.px(lx, 15, rc("orange", 1))

        # Warm flickering lantern rim-light cast onto nearby crate, post & footboard (`x=50..54`)
        cv.px(52, 13, rc("yellow", 4 if boost >= 1 else 3))
        cv.px(52, 14, rc("orange", 4 if boost == 2 else 3))
        cv.px(53, 18, rc("orange", 4 if boost >= 1 else 3))
        if boost == 2:
            # Crisp warm starlight glint beside the swaying storm-lantern
            cv.px(lx + 3, 11, rc("yellow", 4))
            cv.px(lx - 3, 12, rc("yellow", 4))
            cv.px(54, 18, rc("yellow", 4))

        # Subtle warm ground light pool on the front hitch shadow (`x=55..58, y=27`)
        cv.px(55 + dx, 27, rc("cha", 2 if boost >= 1 else 1))
        cv.px(56 + dx, 27, rc("cha", 3 if boost == 2 else 2))

        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v5-sleeping-stone-demon (2x3 = 32x48px, 12 frames)
# ==============================================================================


def _build_sleeping_stone_demon_base() -> Canvas:
    """Stationary 32x48 base of the elven_journey Petrified Sealed Greater Demon (elder_demon motif)."""
    cv = Canvas(32, 48)

    # 1. Grounded contact shadow (`x=2..29, y=43..46`)
    draw_ground_shadow(cv, 15.5, 44.2, 13.0, 2.6)

    # 2. Weathered Mossy Stone Outcrop & Fractured Seal Slab (`x=2..29, y=33..45`)
    outcrop_pts = [
        (3, 44),
        (2, 40),
        (5, 35),
        (11, 33),
        (21, 33),
        (27, 36),
        (29, 41),
        (28, 44),
        (22, 45),
        (9, 45),
    ]
    cv.poly(outcrop_pts, rc("stone", 2))
    for y in range(33, 46):
        for x in range(2, 30):
            if cv.get(x, y)[3] == 0:
                continue
            is_edge = any(
                cv.get(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                cv.px(x, y, rc("stone", 1 if (x + y < 52) else 0))
                continue
            h = hash2d(x // 2, y // 2, 877)
            sun = -(x - 15) * 0.45 - (y - 39) * 0.7
            idx = 4 if sun > 2.5 else (3 if sun > -1.5 else 2)
            if y in (38, 42):
                idx -= 1
            cv.px(x, y, rc("stone" if (h % 3 != 0) else "ibushi", max(1, min(5, idx))))

    # Organic fractured crag boulders & ancient broken rune stone at foot (`x=8..23, y=37..44`)
    boulder_l = [(5, 43), (4, 39), (8, 36), (13, 38), (12, 44)]
    boulder_r = [(19, 44), (18, 38), (23, 36), (27, 40), (26, 44)]
    cv.poly(boulder_l, rc("stone", 3))
    cv.poly(boulder_r, rc("ibushi", 2))
    cv.line(8, 37, 12, 39, rc("stone", 5))
    cv.line(19, 38, 23, 37, rc("stone", 4))
    # Weathered irregular seal stele wedged between roots (`x=12..19, y=38..44`)
    cv.poly([(13, 37), (18, 37), (20, 40), (19, 44), (12, 44), (11, 40)], rc("ibushi", 0))
    cv.poly([(13, 38), (18, 38), (19, 40), (18, 43), (13, 43), (12, 40)], rc("ibushi", 2))
    cv.hline(13, 17, 38, rc("stone", 4))
    cv.px(15, 40, rc("pink", 2))
    cv.px(16, 41, rc("ink", 1))
    cv.px(14, 41, rc("ibushi", 4))

    # 3. Kneeling / Looming Petrified Demon Torso, Draped Robes & Pauldrons (`x=5..26, y=16..38`)
    torso_pts = [
        (7, 37),
        (5, 31),
        (6, 23),
        (5, 19),
        (9, 16),
        (22, 16),
        (26, 19),
        (25, 24),
        (26, 31),
        (24, 37),
    ]
    cv.poly(torso_pts, rc("ibushi", 3))

    # Sculpt 3/4 basalt/granite armor pauldrons, deep robe folds & clawed stone hands
    for y in range(16, 38):
        for x in range(5, 27):
            if cv.get(x, y)[3] == 0:
                continue
            is_edge = any(
                cv.get(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge and y < 36:
                cv.px(x, y, rc("ibushi", 1 if x < 14 and y < 25 else 0))
                continue
            # Top-left directional lighting across rounded shoulders & vertical robe pleats
            pleat = math.sin((x - 15.5) * 1.15) * 0.75
            light = -(x - 15.5) * 0.34 - (y - 24.0) * 0.22 + pleat
            h = hash2d(x, y, 881)
            if light > 2.2:
                idx = 6 if (h % 4 == 0) else 5
            elif light > 0.6:
                idx = 4
            elif light > -1.2:
                idx = 3
            else:
                idx = 2 if (h % 3 != 0) else 1
            ramp = "stone" if (h % 5 == 0 and idx >= 3) else "ibushi"
            cv.px(x, y, rc(ramp, idx))

    # Broad horned-sage mantle collar (`x=7..24, y=16..20`)
    cv.hline(8, 13, 17, rc("ibushi", 6))
    cv.hline(18, 23, 17, rc("ibushi", 4))
    cv.hline(8, 23, 20, rc("ibushi", 1))

    # Heavy petrified clawed hands gripping knees (`x=7..11` & `x=20..24, y=31..36`)
    for hx0, sun_side in ((7, True), (20, False)):
        cv.rect(hx0, 31, hx0 + 4, 35, rc("ibushi", 0))
        for finger in (0, 2, 4):
            cv.vline(hx0 + finger, 31, 35, rc("ibushi", 5 if sun_side else 3))
            cv.px(hx0 + finger, 36, rc("ibushi", 1))

    # 4. Petrified Demon Head (`x=11..20, y=8..18`)
    cv.ellipse(15.5, 13.0, 4.8, 5.0, rc("ibushi", 0))
    for y in range(9, 18):
        for x in range(12, 20):
            if ((x - 15.5) / 4.2) ** 2 + ((y - 13.0) / 4.3) ** 2 <= 1.0:
                sun = -(x - 15.5) * 0.5 - (y - 12.5) * 0.5
                idx = 6 if sun > 1.8 else (5 if sun > 0.3 else (3 if sun > -1.2 else 2))
                cv.px(x, y, rc("ibushi", idx))
    # Stern overhanging brow ridge & deep sunken dark eye sockets (`y=12..14`)
    cv.hline(12, 15, 12, rc("ibushi", 6))
    cv.hline(16, 19, 12, rc("ibushi", 4))
    cv.hline(12, 14, 13, rc("ink", 0))
    cv.hline(17, 19, 13, rc("ink", 0))
    cv.px(15, 14, rc("ibushi", 4))
    cv.px(16, 15, rc("ibushi", 2))

    # 5. Sweeping Curved Ram/Bull-like Stone Horns (`x=3..28, y=4..16`, elder_demon / Greater Demon motif)
    left_horn_spine = [
        (11, 11, 2.1),
        (9, 12, 2.0),
        (7, 12, 1.9),
        (5, 10, 1.7),
        (4, 8, 1.5),
        (4, 6, 1.2),
        (5, 4, 0.9),
        (7, 5, 0.7),
    ]
    right_horn_spine = [
        (20, 11, 2.1),
        (22, 12, 2.0),
        (24, 12, 1.9),
        (26, 10, 1.7),
        (27, 8, 1.5),
        (27, 6, 1.2),
        (26, 4, 0.9),
        (24, 5, 0.7),
    ]
    # Contour pass then ribbed horn body pass
    for spine in (left_horn_spine, right_horn_spine):
        for hx, hy, hr in spine:
            cv.disc(hx, hy, hr + 0.85, rc("ibushi", 0))
    for is_left, spine in ((True, left_horn_spine), (False, right_horn_spine)):
        for seg_i, (hx, hy, hr) in enumerate(spine):
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if dx * dx + dy * dy <= hr * hr + 0.25:
                        ring_dark = (seg_i % 2 == 1 and dy >= 0)
                        if dy < 0 or (is_left and dx < 0):
                            c_idx = 6 if (is_left and seg_i >= 3) else 5
                        elif ring_dark:
                            c_idx = 2
                        else:
                            c_idx = 4 if is_left else 3
                        cv.px(hx + dx, hy + dy, rc("stone" if seg_i == 6 else "ibushi", c_idx))
    # Crisp horn tips (`x=3..28, y=4..8`)
    cv.px(3, 8, rc("ibushi", 0))
    cv.px(3, 7, rc("ibushi", 5))
    cv.px(5, 4, rc("stone", 6))
    cv.px(28, 8, rc("ibushi", 0))
    cv.px(28, 7, rc("ibushi", 3))
    cv.px(26, 4, rc("ibushi", 5))

    # 6. Forest Moss Blankets, Hanging Vines & Tiny Blue Forest Blossoms (80 years of petrification)
    moss_patches = [
        (9, 16), (10, 16), (11, 17), (8, 17), (9, 18), (7, 11), (8, 11),
        (21, 18), (22, 19), (23, 20), (22, 24), (23, 25), (23, 26),
        (8, 27), (9, 28), (8, 29), (10, 34), (11, 35), (21, 35), (22, 36),
        (5, 37), (6, 38), (7, 39), (24, 38), (25, 39), (26, 40),
    ]
    for idx, (mx, my) in enumerate(moss_patches):
        cv.px(mx, my, rc("moss", 2 + (idx % 4)))
    # Hanging forest vine tendrils down left chest & right robe
    for vy in range(18, 28):
        cv.px(9 + (vy % 2), vy, rc("foliage", 2 if vy % 3 == 0 else 4))
    for vy in range(20, 31):
        cv.px(22 - (vy % 2), vy, rc("foliage", 1 if vy % 2 == 0 else 3))

    # Delicate blue forest flowers blooming at the base (`x=4..9` & `x=23..27, y=41..44`)
    for fx, fy in ((5, 42), (7, 43), (25, 42), (27, 43)):
        cv.px(fx - 1, fy + 1, rc("foliage", 2))
        cv.px(fx + 1, fy + 1, rc("foliage", 3))
        cv.px(fx, fy, rc("blue", 4))
        cv.px(fx + 1, fy, rc("blue", 5))
        cv.px(fx, fy - 1, rc("white", 6))

    # 7. Static Hairline Seal Cracks across Brow (`y=10..12`) and Chest (`y=21..29`)
    crack_pixels = [
        (15, 10), (16, 11), (15, 12),
        (15, 21), (14, 22), (15, 23), (16, 24), (15, 25), (14, 26), (13, 27),
        (17, 23), (18, 22), (17, 25), (18, 26), (16, 27), (15, 28),
    ]
    for cx_p, cy_p in crack_pixels:
        cv.px(cx_p, cy_p, rc("ink", 1))

    return cv


def build_sleeping_stone_demon() -> list[Canvas]:
    """`bd-v5-sleeping-stone-demon` (`32x48`px, 12f): elven_journey Petrified Greater Demon."""
    base = _build_sleeping_stone_demon_base()
    frames: list[Canvas] = []

    brow_fissure = [(15, 10), (16, 11), (15, 12)]
    chest_core = [(15, 23), (16, 24), (15, 25)]
    chest_veins = [
        (15, 21), (14, 22), (17, 23), (18, 22),
        (14, 26), (13, 27), (17, 25), (18, 26), (16, 27), (15, 28),
    ]

    for f in range(12):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / 12.0)
        pulse = 0.5 + 0.5 * math.sin(phase)

        # 1. Pulsing dark-violet & golden-amber demonic mana inside chest & brow fissures
        for idx, (vx, vy) in enumerate(chest_veins):
            wave = math.sin(phase - idx * 0.55)
            if wave > 0.45:
                cv.px(vx, vy, rc("pink", 3 if wave > 0.78 else 2))
            elif wave > -0.15:
                cv.px(vx, vy, rc("ink", 2))
            else:
                cv.px(vx, vy, rc("ink", 1))

        for cx_p, cy_p in chest_core:
            if pulse > 0.72:
                cv.px(cx_p, cy_p, rc("yellow", 5 if cx_p == 16 and cy_p == 24 else 4))
            elif pulse > 0.35:
                cv.px(cx_p, cy_p, rc("pink", 3))
            else:
                cv.px(cx_p, cy_p, rc("pink", 2))

        for bx, by in brow_fissure:
            cv.px(bx, by, rc("yellow", 4) if (pulse > 0.65 and by == 11) else rc("pink", 3 if pulse > 0.3 else 2))

        # Subtle ominous crimson-violet pinpoint glint deep inside sunken stone eyes on peak frames
        if pulse > 0.55:
            eye_c = rc("yellow", 4) if pulse > 0.82 else rc("pink", 3)
            cv.px(13, 13, eye_c)
            cv.px(18, 13, eye_c)

        # 2. Leaking dark-violet miasma wisps & golden-amber sparks curling upward (12-frame loop)
        emitters = [
            (15.0, 22.0, 9.0, 0.0, True),    # Chest central miasma + amber spark
            (13.0, 26.0, 8.0, 0.33, False),  # Left rib fissure wisp
            (18.0, 25.0, 8.0, 0.66, True),   # Right chest fissure wisp + amber spark
            (16.0, 10.0, 7.5, 0.50, True),   # Brow seal leak rising past horns (`y=2..9`)
        ]
        for em_i, (ex, ey, rise_h, offset, has_gold) in enumerate(emitters):
            for step in range(2):
                prog = ((f / 12.0) + offset + step * 0.5) % 1.0
                wy = int(round(ey - prog * rise_h))
                wx = int(round(ex + math.sin(prog * 5.2 + em_i * 1.7) * 1.8))
                if wy < 1 or wy >= 47:
                    continue
                if prog < 0.28:
                    # Hot golden-amber / bright violet spark emerging from crack
                    cv.px(wx, wy, rc("yellow", 5 if prog < 0.14 else 4) if has_gold else rc("pink", 4))
                    cv.px_if_empty(wx, wy + 1, rc("ink", 2))
                elif prog < 0.65:
                    # Dark-violet miasma curl (`pink[2..3]` framed by `ink[1..2]`)
                    cv.px(wx, wy, rc("pink", 2 if prog > 0.48 else 3))
                    cv.px_if_empty(wx + (1 if em_i % 2 == 0 else -1), wy, rc("ink", 1))
                elif prog < 0.90:
                    # Dissipating dark-violet miasma mote
                    cv.px(wx, wy, rc("ink", 2 if prog < 0.78 else 1))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. bd-v5-ring-lotus-shrine (2x2 = 32x32px, 12 frames)
# ==============================================================================


def _build_ring_lotus_shrine_base() -> Canvas:
    """Stationary 32x32 base of the elven_journey Mirrored-Lotus (*거울연꽃*) Sanctuary Basin."""
    cv = Canvas(32, 32)

    # 1. Grounded contact shadow (`cx=15.5, cy=28.0`)
    draw_ground_shadow(cv, 15.5, 28.0, 12.2, 2.6)

    # 2. Stepped Octagonal White-Marble Pedestal Base (`x=5..26, y=23..28`)
    # Lower octagonal step (`x=5..26, y=25..28`)
    cv.poly([(7, 24), (24, 24), (26, 26), (24, 28), (7, 28), (5, 26)], rc("coolwhite", 0))
    cv.hline(7, 24, 25, rc("white", 6))
    cv.hline(6, 15, 26, rc("white", 5))
    cv.hline(16, 25, 26, rc("coolwhite", 3))
    cv.hline(7, 15, 27, rc("white", 3))
    cv.hline(16, 24, 27, rc("coolwhite", 2))

    # Upper pedestal collar & fluted marble waist (`x=9..22, y=19..24`)
    cv.rect(8, 23, 23, 24, rc("coolwhite", 1))
    cv.hline(9, 17, 23, rc("white", 5))
    cv.hline(18, 22, 23, rc("coolwhite", 3))
    for y in range(19, 23):
        cv.px(9, y, rc("coolwhite", 0))
        cv.px(22, y, rc("coolwhite", 0))
        for x in range(10, 22):
            flute = ((x - 10) % 3 == 1)
            if y == 20:
                # Gold filigree waist band
                cv.px(x, y, rc("yellow", 5 if x < 15 else (4 if x < 19 else 3)))
            elif x < 15:
                cv.px(x, y, rc("white", 5 if not flute else 3))
            elif x < 19:
                cv.px(x, y, rc("white", 4 if not flute else 2))
            else:
                cv.px(x, y, rc("coolwhite", 2 if not flute else 1))

    # 3. Carved Octagonal White-Marble Basin Bowl (`x=3..28, y=7..19`)
    # Sculpted lower marble bowl facets (`y=14..19`)
    bowl_pts = [
        (3, 12),
        (7, 8),
        (24, 8),
        (28, 12),
        (27, 15),
        (23, 19),
        (8, 19),
        (4, 15),
    ]
    cv.poly(bowl_pts, rc("coolwhite", 0))
    for y in range(14, 19):
        for x in range(4, 28):
            if cv.get(x, y)[3] == 0:
                continue
            is_edge = any(
                cv.get(x + dx, y + dy)[3] == 0 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                cv.px(x, y, rc("coolwhite", 0))
                continue
            # Three visible octagonal front facets (`x<11` sunlit left, `11..20` front, `>20` shaded right)
            if x in (11, 20):
                cv.px(x, y, rc("white", 5 if x == 11 else 2))
            elif x < 11:
                cv.px(x, y, rc("white", 5 if y < 17 else 4))
            elif x <= 20:
                cv.px(x, y, rc("white", 4 if y < 17 else 3))
            else:
                cv.px(x, y, rc("coolwhite", 2 if y < 17 else 1))

    # 4. 3/4 Octagonal White-Marble Rim (`y=7..15`) with Gold Filigree Trim (`yellow[3..5]`)
    rim_outer = [(3, 11), (7, 7), (24, 7), (28, 11), (28, 13), (24, 16), (7, 16), (3, 13)]
    cv.poly(rim_outer, rc("white", 5))
    for y in range(7, 17):
        for x in range(3, 29):
            if cv.get(x, y)[3] == 0 or y >= 16:
                continue
            top_empty = cv.get(x, y - 1)[3] == 0
            left_empty = cv.get(x - 1, y)[3] == 0
            right_empty = cv.get(x + 1, y)[3] == 0
            if top_empty and y <= 9:
                cv.px(x, y, rc("coolwhite", 1))
            elif left_empty:
                cv.px(x, y, rc("coolwhite", 1))
            elif right_empty:
                cv.px(x, y, rc("coolwhite", 0))
            elif y <= 14:
                cv.px(x, y, rc("white", 6 if (x + y < 28) else 5))

    # Gold filigree inlay ring tracing the octagonal marble rim (`yellow[3..5]`)
    cv.hline(8, 23, 8, rc("yellow", 4))
    cv.hline(8, 16, 15, rc("yellow", 5))
    cv.hline(17, 23, 15, rc("yellow", 4))
    cv.line(4, 11, 7, 8, rc("yellow", 5))
    cv.line(4, 12, 7, 15, rc("yellow", 4))
    cv.line(24, 8, 27, 11, rc("yellow", 3))
    cv.line(24, 15, 27, 12, rc("yellow", 3))

    # 5. Mirror-Still Sapphire Water Pool (`x=5..26, y=9..14`)
    water_pts = [(5, 11), (8, 9), (23, 9), (26, 11), (26, 12), (23, 14), (8, 14), (5, 12)]
    cv.poly(water_pts, rc("blue", 3))
    for y in range(9, 15):
        for x in range(5, 27):
            if cv.get(x, y) != rc("blue", 3):
                continue
            if y == 9:
                # Deep sapphire shadow beneath north marble rim
                cv.px(x, y, rc("blue", 1) if x > 10 else rc("blue", 2))
            elif y == 10:
                cv.px(x, y, rc("blue", 2) if (x + y) % 3 == 0 else rc("blue", 3))
            elif y in (11, 12):
                cv.px(x, y, rc("glass", 4) if (7 <= x <= 11 or 20 <= x <= 23) else rc("blue", 3))
            else:
                cv.px(x, y, rc("blue", 4) if x < 18 else rc("blue", 3))

    # 6. Sculpted Silver-Crystal Mirrored Lotus Blossom (*거울연꽃 / 鏡蓮華*, `x=9..22, y=4..12`)
    # Silver-jade floating lotus pad beneath blossom (`x=9..22, y=11..13`)
    cv.ellipse(15.5, 11.9, 6.0, 1.7, rc("teal", 1))
    cv.hline(10, 20, 12, rc("teal", 3))
    cv.hline(11, 16, 12, rc("teal", 4))
    cv.px(10, 11, rc("teal", 5))
    cv.px(21, 11, rc("teal", 2))

    # Sculpted separated pointed silver-crystal petals (`white[5..6]`/`coolwhite[3..5]`/`glass[6]`)
    # Outer left & right spreading wing petals (`x=9..12` and `x=19..22, y=8..11`)
    for px_c, c_col in (
        ((9, 9), rc("coolwhite", 2)), ((10, 8), rc("white", 6)), ((10, 9), rc("white", 5)),
        ((10, 10), rc("glass", 6)), ((11, 9), rc("coolwhite", 4)), ((11, 10), rc("coolwhite", 3)),
        ((22, 9), rc("coolwhite", 1)), ((21, 8), rc("white", 5)), ((21, 9), rc("coolwhite", 4)),
        ((21, 10), rc("glass", 5)), ((20, 9), rc("coolwhite", 3)), ((20, 10), rc("tile", 3)),
    ):
        cv.px(px_c[0], px_c[1], c_col)

    # Ice-sapphire petal facet valleys separating outer wings from mid petals (`x=12` & `x=19`)
    cv.vline(12, 8, 10, rc("coolwhite", 1))
    cv.vline(19, 8, 10, rc("coolwhite", 1))

    # Upper-left & upper-right pointed crystal petals (`x=12..14` and `x=17..19, y=5..10`)
    cv.px(12, 6, rc("white", 6))
    cv.px(13, 6, rc("white", 6))
    cv.px(13, 7, rc("white", 5))
    cv.px(13, 8, rc("glass", 6))
    cv.px(13, 9, rc("white", 5))
    cv.px(19, 6, rc("coolwhite", 4))
    cv.px(18, 6, rc("white", 5))
    cv.px(18, 7, rc("coolwhite", 5))
    cv.px(18, 8, rc("glass", 5))
    cv.px(18, 9, rc("coolwhite", 4))

    # Facet crease around the central upright crown petal (`x=14` and `x=17`)
    cv.vline(14, 6, 9, rc("glass", 5))
    cv.vline(17, 6, 9, rc("tile", 4))

    # Central tall spire petal (`x=15..16, y=4..9`) + golden-starlight heart + front cupped petal (`y=10..11`)
    cv.px(15, 4, rc("white", 6))
    cv.px(16, 4, rc("coolwhite", 5))
    cv.px(15, 5, rc("white", 6))
    cv.px(16, 5, rc("white", 5))
    cv.px(15, 6, rc("white", 6))
    cv.px(16, 6, rc("glass", 6))
    # Golden-silver Mirrored-Lotus stamen heart (`x=15..16, y=7..8`)
    cv.px(15, 7, rc("yellow", 5))
    cv.px(16, 7, rc("yellow", 4))
    cv.px(15, 8, rc("white", 6))
    cv.px(16, 8, rc("yellow", 5))
    # Front cupped crystal petals (`x=13..18, y=10..11`)
    cv.hline(13, 18, 10, rc("coolwhite", 3))
    cv.hline(14, 17, 10, rc("white", 6))
    cv.hline(13, 18, 11, rc("coolwhite", 2))
    cv.hline(14, 16, 11, rc("glass", 6))

    # 7. ancient_hero-Blue Moonflowers (*푸른 달맞이꽃* / Blue Blossoms) at Basin Foot (`x=3..10` & `x=21..28, y=24..29`)
    # Foliage clusters first
    leaf_coords = [
        (4, 27), (5, 28), (6, 28), (7, 29), (8, 28), (3, 28),
        (23, 28), (24, 29), (25, 28), (26, 28), (27, 27), (28, 28),
    ]
    for idx, (lx, ly) in enumerate(leaf_coords):
        cv.px(lx, ly, rc("foliage", 2 + (idx % 3)))
    cv.px(4, 26, rc("foliage", 5))
    cv.px(27, 26, rc("foliage", 4))

    # Delicate 4-petal blue moonflowers with crisp white/gold centers
    blossoms = [(5, 26), (8, 27), (23, 27), (26, 26)]
    for bx, by in blossoms:
        cv.px(bx - 1, by, rc("blue", 5))
        cv.px(bx + 1, by, rc("blue", 4))
        cv.px(bx, by - 1, rc("glass", 6))
        cv.px(bx, by + 1, rc("blue", 3))
        cv.px(bx, by, rc("white", 6))

    return cv


def build_ring_lotus_shrine() -> list[Canvas]:
    """`bd-v5-ring-lotus-shrine` (`32x32`px, 12f): Mirrored-Lotus Sanctuary Basin."""
    base = _build_ring_lotus_shrine_base()
    frames: list[Canvas] = []

    # Water coordinates eligible for subtle starlight ripple arcs (outside the central lotus)
    left_ripple_inner = [(9, 11), (9, 12), (10, 13)]
    left_ripple_mid = [(7, 11), (7, 12), (8, 10), (8, 13)]
    left_ripple_outer = [(6, 11), (6, 12), (7, 13)]

    right_ripple_inner = [(22, 11), (22, 12), (21, 13)]
    right_ripple_mid = [(24, 11), (24, 12), (23, 10), (23, 13)]
    right_ripple_outer = [(25, 11), (25, 12), (24, 13)]

    # 4 starlight twinkle anchors: left water, right water, lotus crown, front rim reflection
    twinkles = [
        (8, 11, rc("white", 6), rc("glass", 6), 0),
        (23, 12, rc("white", 6), rc("glass", 6), 3),
        (15, 3, rc("white", 6), rc("yellow", 5), 6),
        (12, 13, rc("yellow", 5), rc("glass", 6), 9),
    ]

    for f in range(12):
        cv = base.clone()

        # 1. Expanding concentric mirror-water ripples (`f % 6` cycle on left, `(f + 3) % 6` on right)
        l_stage = f % 6
        l_groups = [left_ripple_inner, left_ripple_mid, left_ripple_outer]
        if l_stage < 3:
            c_rip = rc("glass", 6 if l_stage == 1 else 5)
            for rx, ry in l_groups[l_stage]:
                cv.px(rx, ry, c_rip)
        elif l_stage == 3:
            for rx, ry in left_ripple_outer:
                cv.px(rx, ry, rc("blue", 4))

        r_stage = (f + 3) % 6
        r_groups = [right_ripple_inner, right_ripple_mid, right_ripple_outer]
        if r_stage < 3:
            c_rip = rc("glass", 6 if r_stage == 1 else 5)
            for rx, ry in r_groups[r_stage]:
                cv.px(rx, ry, c_rip)
        elif r_stage == 3:
            for rx, ry in right_ripple_outer:
                cv.px(rx, ry, rc("blue", 4))

        # 2. Shimmering crystal-petal specular gleam on the Mirrored Lotus itself
        lotus_gleam = (f % 4)
        if lotus_gleam == 0:
            cv.px(12, 8, rc("white", 6))
            cv.px(19, 8, rc("glass", 6))
        elif lotus_gleam == 1:
            cv.px(15, 7, rc("white", 6))
            cv.px(16, 7, rc("yellow", 5))
        elif lotus_gleam == 2:
            cv.px(19, 7, rc("white", 6))
            cv.px(11, 9, rc("glass", 6))
        else:
            cv.px(15, 5, rc("yellow", 5))
            cv.px(16, 5, rc("white", 6))

        # 3. Twinkling starlight reflections on water & above crystal crown
        for tx, ty, c_core, c_arm, offset in twinkles:
            age = (f - offset) % 12
            if age == 0:
                cv.px(tx, ty, c_arm)
            elif age == 1:
                if ty <= 4:
                    draw_sparkle(cv, tx, ty, 2, core=c_core, arm=c_arm)
                else:
                    # Horizontal mirror glint on still water surface
                    cv.px(tx - 1, ty, c_arm)
                    cv.px(tx, ty, c_core)
                    cv.px(tx + 1, ty, c_arm)
            elif age == 2:
                cv.px(tx, ty, c_core)
            elif age == 3:
                cv.px(tx, ty, c_arm)

        frames.append(cv)

    return frames


# ==============================================================================
# Entrypoint
# ==============================================================================


def build_all() -> None:
    """Generate and mechanically verify all 5 W08 kits against `fable-city.json`."""
    save_png_kit("bd-v5-iron-cemetery-fence", build_iron_cemetery_fence(), rep_frame=0)
    save_png_kit("bd-v5-stone-balustrade-ew", build_stone_balustrade_ew(), rep_frame=0)
    save_png_kit("bd-v5-escort-wagon-camp", build_escort_wagon_camp(), rep_frame=2)
    save_png_kit("bd-v5-sleeping-stone-demon", build_sleeping_stone_demon(), rep_frame=2)
    save_png_kit("bd-v5-ring-lotus-shrine", build_ring_lotus_shrine(), rep_frame=2)


if __name__ == "__main__":
    build_all()
