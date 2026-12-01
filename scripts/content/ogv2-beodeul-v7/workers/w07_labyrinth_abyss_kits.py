#!/usr/bin/env python3
"""Worker W07 — Ecological Labyrinth Camp & Vertical Great-Chasm Citadel Kits (`beodeul-ogv2-v7`).

Authors 22 multi-frame 16px-grid 3/4 top-down pixel-art kits (`bd-v7-kit-*`) strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`):
  - Axis 4 (11 kits): Ecological Labyrinth & Monster-Gastronomy Camp
  - Axis 6 (11 kits): Vertical Great-Chasm Expedition & Dark Gothic Citadel (incl. EW & NS bridges)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft_v7 import (  # noqa: E402
    BATCH_DIR,
    Canvas,
    contour_opaque,
    draw_flame,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    fill_wood_planks,
    hash2d,
    rc,
    save_v7_piece,
    scatter_moss,
)


# ==============================================================================
# Validation Helpers
# ==============================================================================


def _assert_static_cells(
    kit_id: str,
    frames: list[Canvas],
    animated_cells: set[tuple[int, int]],
) -> None:
    """Verify every non-animated 16x16 tile cell is 100% byte-identical across frames."""
    if len(frames) <= 1:
        return
    ref = frames[0]
    tw, th = ref.w // 16, ref.h // 16
    for cy in range(th):
        for cx in range(tw):
            if (cx, cy) in animated_cells:
                continue
            x0, y0 = cx * 16, cy * 16
            block0 = [ref.buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
            for fi in range(1, len(frames)):
                block_f = [frames[fi].buf[y][x0 : x0 + 16] for y in range(y0, y0 + 16)]
                if block_f != block0:
                    raise AssertionError(
                        f"{kit_id}: stationary cell ({cx},{cy}) changed in frame {fi}"
                    )


def _assert_opaque_cells(
    kit_id: str,
    frames: list[Canvas],
    opaque_cells: list[tuple[int, int]],
) -> None:
    """Verify every pixel in each walkable bridge deck cell has alpha == 255."""
    for fi, cv in enumerate(frames):
        for cx, cy in opaque_cells:
            x0, y0 = cx * 16, cy * 16
            for y in range(y0, y0 + 16):
                for x in range(x0, x0 + 16):
                    if cv.get(x, y)[3] != 255:
                        raise AssertionError(
                            f"{kit_id} f{fi}: cell ({cx},{cy}) pixel ({x},{y}) is not 100% opaque!"
                        )


def _draw_shaded_cylinder(
    cv: Canvas,
    cx: int,
    y0: int,
    y1: int,
    rx: int,
    ramp: str,
    *,
    contour_idx: int = 0,
    lit_boost: int = 0,
) -> None:
    """Sculpt a vertical 3/4 cylinder shaft with top-left directional highlight & dark contour."""
    for y in range(y0, y1 + 1):
        for dx in range(-rx, rx + 1):
            x = cx + dx
            if abs(dx) == rx:
                cv.px(x, y, rc(ramp, contour_idx))
            else:
                norm = dx / max(1.0, rx)
                if norm < -0.45:
                    idx = 5 + lit_boost
                elif norm < -0.05:
                    idx = 6 + lit_boost
                elif norm < 0.35:
                    idx = 4 + lit_boost
                elif norm < 0.72:
                    idx = 3
                else:
                    idx = 2
                cv.px(x, y, rc(ramp, idx))


# ==============================================================================
# AXIS 4 — Ecological Labyrinth & Monster-Gastronomy Camp (Kits 1..11)
# ==============================================================================


def build_dungeon_wok_cauldron() -> list[Canvas]:
    """1. `bd-v7-kit-dungeon-wok-cauldron` (`3x2` = `48x32`px, `12f`)."""
    w, h, nf = 48, 32, 12
    base = Canvas(w, h)

    # Contact shadows under stone hearth, woodpile, and chopping block
    draw_ground_shadow(base, 24, 25, 20, 5.5)
    draw_ground_shadow(base, 8, 25, 6, 3.5)
    draw_ground_shadow(base, 40, 25, 6, 3.5)

    # Left side (cell 0,1): stacked firewood logs & spice crock on flat stone slab
    fill_stone_top(base, 2, 20, 12, 28, ramp="flagstone", base=4, slab_w=5, slab_h=4)
    for lx, ly in ((4, 23), (7, 23), (5, 21)):
        base.rect(lx, ly, lx + 4, ly + 2, rc("wood", 4))
        base.hline(lx, lx + 4, ly, rc("cedar", 5))
        base.px(lx, ly + 1, rc("cream", 4))
        base.frame(lx - 1, ly - 1, lx + 4, ly + 2, rc("wood", 0))
    # Small glazed red spice jar at (3..6, 15..20)
    base.rect(4, 16, 7, 19, rc("aka", 4))
    base.px(5, 17, rc("aka", 6))
    base.hline(4, 7, 15, rc("straw", 4))
    base.frame(3, 15, 8, 20, rc("aka", 0))

    # Right side (cell 2,1): wooden butcher stump with cleaver & ceramic bowls
    _draw_shaded_cylinder(base, 41, 19, 27, 4, "cedar")
    base.ellipse(41, 19, 4, 2, rc("cream", 4))
    base.ring_ellipse(41, 19, 4.2, 2.2, 1.0, rc("wood", 1))
    # Iron cleaver embedded on stump top
    base.rect(39, 15, 43, 17, rc("steel", 5))
    base.hline(39, 43, 15, rc("steel", 6))
    base.rect(43, 16, 45, 17, rc("wood", 2))
    # Stacked bowls beside hearth (36..39, 23..27)
    base.ellipse(37, 25, 2.5, 1.8, rc("cream", 5))
    base.ring_ellipse(37, 25, 2.6, 1.9, 1.0, rc("stone", 1))

    # Center stone circular fire-pit ring (x=13..34, y=18..29)
    for y in range(18, 30):
        for x in range(13, 35):
            d = ((x - 23.5) / 11.0) ** 2 + ((y - 23.5) / 6.0) ** 2
            if d <= 1.0:
                ang_lit = 1 if x < 23 else -1
                h_val = hash2d(x // 2, y // 2, 19) % 3
                base.px(x, y, rc("stone", 3 + ang_lit + (1 if h_val == 0 else 0)))
    base.ring_ellipse(23.5, 23.5, 11.2, 6.2, 1.1, rc("stone", 0))
    # Dark hearth fire-mouth opening in front (x=19..28, y=23..28)
    base.rect(19, 23, 28, 28, rc("ink", 0))
    base.hline(18, 29, 22, rc("stone", 5))
    # Charred embers logs inside grate
    base.hline(20, 27, 27, rc("wood", 1))
    base.hline(21, 26, 26, rc("red", 2))

    # Massive 3/4 cast-iron wok-cauldron resting on stone ring (x=12..35, y=9..23)
    for y in range(12, 23):
        ry_t = (y - 12) / 10.0
        rx_row = 12.0 * math.sqrt(max(0.15, 1.0 - (ry_t * 0.72) ** 2))
        for x in range(int(23.5 - rx_row - 1), int(23.5 + rx_row + 2)):
            dx = (x - 23.5) / max(1.0, rx_row)
            if abs(dx) <= 1.0:
                if abs(dx) > 0.86 or y >= 21:
                    c = rc("kuro", 0)
                elif dx < -0.35:
                    c = rc("ibushi", 4 if y < 17 else 3)
                elif dx < 0.25:
                    c = rc("kuro", 3 if y < 18 else 2)
                else:
                    c = rc("kuro", 1)
                base.px(x, y, c)
    # Wok iron loop handles on left (x=10..12, y=12..15) and right (x=35..37, y=12..15)
    base.frame(10, 12, 12, 15, rc("kuro", 0))
    base.px(11, 12, rc("steel", 5))
    base.frame(35, 12, 37, 15, rc("kuro", 0))
    base.px(36, 12, rc("steel", 4))

    # Wok top rim & rich scarlet monster-stew surface (cx=23.5, cy=12.5, rx=11, ry=4.8)
    base.ellipse(23.5, 12.5, 11.2, 5.0, rc("kuro", 0))
    base.ellipse(23.5, 12.5, 10.2, 4.1, rc("steel", 4))
    base.ellipse(23.5, 12.7, 9.2, 3.4, rc("red", 3))
    base.ellipse(23.0, 12.5, 7.6, 2.6, rc("orange", 3))
    # Simmering stew ingredients: mushroom cap, green herb, meat chunk (stationary outside center anim)
    base.ellipse(18, 12, 2.0, 1.3, rc("cream", 5))
    base.px(18, 12, rc("cha", 4))
    base.ellipse(28, 13, 2.0, 1.2, rc("foliage", 5))
    base.px(27, 12, rc("foliage", 6))
    # Wooden stirring ladle handle leaning top-left inside cell (1,0) (x=16..20, y=6..11)
    base.line(16, 6, 20, 11, rc("cedar", 5))
    base.line(17, 6, 21, 11, rc("wood", 2))

    # Animate ONLY center column cells (1,0) and (1,1) -> x=16..31!
    frames: list[Canvas] = []
    bubble_pts = [(21, 12), (25, 13), (23, 11), (26, 11), (20, 14), (24, 14)]
    for fi in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * fi / nf

        # 1) Hearth flames dancing in fire-mouth (x=20..27, y=23..27, strictly inside x=16..31)
        for fx in range(20, 28):
            fh = 2 + int(round(1.3 * math.sin(phase + fx * 0.9)))
            for dy in range(max(1, fh)):
                fy = 27 - dy
                col = rc("yellow", 5) if dy == 0 else (rc("orange", 4) if dy == 1 else rc("red", 3))
                cv.px(fx, fy, col)

        # 2) Bubbling scarlet-gold broth rings (strictly inside x=17..30, y=10..15)
        b1 = bubble_pts[fi % len(bubble_pts)]
        b2 = bubble_pts[(fi + 3) % len(bubble_pts)]
        for idx_b, (bx, by) in enumerate((b1, b2)):
            sub = (fi + idx_b * 2) % 4
            if sub == 0:
                cv.px(bx, by, rc("yellow", 4))
            elif sub in (1, 2):
                cv.px(bx - 1, by, rc("orange", 4))
                cv.px(bx + 1, by, rc("orange", 4))
                cv.px(bx, by - 1, rc("yellow", 5))
                cv.px(bx, by, rc("red", 2))
            else:
                cv.px(bx, by - 1, rc("white", 6))

        # 3) Rising hot savory steam curls in cell (1,0) (x=18..29, y=1..9)
        for s_idx, base_sx in enumerate((21, 26)):
            prog = ((fi / nf) + s_idx * 0.5) % 1.0
            sy = int(round(9 - prog * 7))
            sx = base_sx + int(round(math.sin(phase + s_idx * 2.1) * 1.5))
            if 1 <= sy <= 9 and 17 <= sx <= 30:
                c_st = rc("white", 6) if prog < 0.45 else rc("cream", 5)
                cv.px(sx, sy, c_st)
                if prog < 0.7 and sy + 1 <= 9:
                    cv.px(sx + (1 if s_idx == 0 else -1), sy + 1, rc("white", 4))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-dungeon-wok-cauldron", frames, {(1, 0), (1, 1)})
    return frames


def build_monster_feast_picnic() -> list[Canvas]:
    """2. `bd-v7-kit-monster-feast-picnic` (`3x2` = `48x32`px, `8f`)."""
    w, h, nf = 48, 32, 8
    base = Canvas(w, h)

    # Woven camp picnic mat with crimson border & corner tassels (x=3..44, y=9..29)
    draw_ground_shadow(base, 24, 21, 21, 9)
    for y in range(10, 29):
        for x in range(4, 44):
            if y in (10, 28) or x in (4, 43):
                c = rc("straw", 0)
            elif y in (11, 27) or x in (5, 42):
                c = rc("aka", 3 if (x + y) % 2 == 0 else 4)
            else:
                weave = ((x // 2) + (y // 2)) % 2
                c = rc("straw", 4 if weave == 0 else 3)
            base.px(x, y, c)
    # Mat tassels on left & right edges
    for ty in range(12, 28, 3):
        base.hline(2, 3, ty, rc("straw", 5))
        base.hline(44, 45, ty, rc("straw", 4))

    # Low wooden serving board across middle of mat (x=10..37, y=13..24)
    fill_wood_planks(base, 10, 13, 37, 24, ramp="cedar", base=4, plank_size=4)
    base.hline(10, 37, 25, rc("wood", 1))

    # Left side (cell 0,0 / 0,1): bread basket & wooden camp mugs (x=5..12, y=12..25)
    base.ellipse(8, 16, 2.8, 2.0, rc("cha", 4))
    base.ellipse(8, 15, 2.0, 1.3, rc("yellow", 4))
    base.ring_ellipse(8, 16, 3.0, 2.2, 0.9, rc("wood", 0))
    # Mushroom & herb skewers on lower-left board (x=11..18, y=19..23)
    for sy_off, sx_off in ((19, 12), (21, 13)):
        base.hline(sx_off, sx_off + 6, sy_off, rc("straw", 5))
        base.disc(sx_off + 1, sy_off, 1.2, rc("aka", 4))
        base.disc(sx_off + 3, sy_off, 1.2, rc("foliage", 5))
        base.disc(sx_off + 5, sy_off, 1.2, rc("cream", 5))

    # Centerpiece (x=17..30, y=10..20): iron platter with roasted giant scorpion tail!
    base.ellipse(23.5, 17.5, 7.2, 4.0, rc("kuro", 1))
    base.ring_ellipse(23.5, 17.5, 7.5, 4.2, 1.0, rc("steel", 4))
    # Garnish greens under tail
    for gx, gy in ((18, 18), (20, 19), (27, 19), (29, 17)):
        base.disc(gx, gy, 1.3, rc("foliage", 4))
    # Segmented roasted crimson-amber scorpion tail curling up-left (strictly inside x=17..30, y=9..19)
    seg_pts = [(27, 18, 2.3), (24, 18, 2.5), (21, 17, 2.4), (19, 15, 2.1), (20, 12, 1.8), (23, 11, 1.5)]
    for sx, sy, sr in seg_pts:
        base.disc(sx, sy, sr + 0.5, rc("aka", 0))
        base.disc(sx, sy, sr, rc("rooftile", 3))
        base.px(sx - 1, sy - 1, rc("orange", 5))
        base.px(sx, sy - 1, rc("rooftile", 5))
    # Crispy roasted stinger tip pointing toward center (x=25..26, y=11..12)
    base.line(24, 11, 26, 12, rc("cream", 5))
    base.px(26, 13, rc("aka", 1))

    # Right side (x=32..40, y=13..24): two golden monster-broth soup bowls!
    for bx, by in ((35, 15), (37, 21)):
        base.ellipse(bx, by + 1, 3.2, 2.2, rc("wood", 1))
        base.ellipse(bx, by, 3.2, 2.0, rc("wood", 4))
        base.ellipse(bx, by, 2.3, 1.3, rc("yellow", 4))
        base.px(bx - 1, by, rc("orange", 4))
        base.px(bx + 1, by, rc("foliage", 5))

    # Animate ONLY top-center (1,0) and top-right (2,0) steam + broth glints!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * fi / nf
        # Savory steam above roasted scorpion platter in (1,0) (x=18..29, y=2..9)
        for s_i, sx0 in enumerate((21, 26)):
            p = ((fi / nf) + s_i * 0.5) % 1.0
            sy = int(round(8 - p * 6))
            sx = sx0 + int(round(math.sin(phase + s_i * 2.0) * 1.2))
            if 2 <= sy <= 8 and 17 <= sx <= 30:
                cv.px(sx, sy, rc("white", 6 if p < 0.5 else 4))
        # Steam & broth sparkle above top soup bowl in (2,0) (x=33..38, y=7..15)
        p_soup = (fi / nf)
        sy_b = int(round(12 - p_soup * 5))
        sx_b = 35 + (1 if fi % 4 < 2 else 0)
        if 7 <= sy_b <= 12:
            cv.px(sx_b, sy_b, rc("white", 5))
        if fi in (1, 5):
            cv.px(35, 15, rc("yellow", 5))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-monster-feast-picnic", frames, {(1, 0), (2, 0)})
    return frames


def build_living_armor_alcove() -> list[Canvas]:
    """3. `bd-v7-kit-living-armor-alcove` (`3x2` = `48x32`px, `8f`)."""
    w, h, nf = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 27, 21, 4.2)
    # Dungeon stone alcove back-wall & stepped plinth (x=2..45, y=3..29)
    fill_ashlar(base, 3, 4, 44, 23, ramp="stone", base=3, course_h=5, block_w=7)
    # Recessed dark niches behind each of the 3 suits of armor
    for nx in (6, 20, 34):
        base.rect(nx, 6, nx + 7, 22, rc("ink", 0))
        base.hline(nx, nx + 7, 6, rc("stone", 1))
        base.vline(nx, 6, 22, rc("stone", 1))
        base.vline(nx + 7, 6, 22, rc("stone", 4))
    # Top cornice shelf & bottom stepped dais
    fill_stone_top(base, 2, 2, 45, 5, ramp="stone", base=5, slab_w=8, slab_h=3)
    fill_stone_top(base, 2, 23, 45, 28, ramp="pavement", base=4, slab_w=7, slab_h=3)
    base.hline(2, 45, 29, rc("pavement", 0))
    scatter_moss(base, 3, 3, 44, 27, density=9, seed=31)

    # Sculpt 3 antique full-plate knight suits centered at cx = 10, 24, 38
    centers = (10, 24, 38)
    for idx_k, cx in enumerate(centers):
        # Plume crest
        plume_ramp = "aka" if idx_k == 1 else "kawara"
        base.rect(cx - 1, 4, cx + 1, 6, rc(plume_ramp, 4))
        base.px(cx, 3, rc(plume_ramp, 5))
        # Helmet dome & visor (y=6..11)
        base.rect(cx - 3, 6, cx + 2, 11, rc("steel", 4))
        base.hline(cx - 2, cx + 1, 6, rc("steel", 6))
        base.frame(cx - 3, 6, cx + 2, 11, rc("steel", 0))
        base.hline(cx - 2, cx + 1, 9, rc("ink", 0))  # Dark visor slit
        # Broad pauldrons & breastplate (y=11..18)
        base.rect(cx - 5, 12, cx + 4, 15, rc("steel", 4))
        base.hline(cx - 4, cx - 2, 12, rc("steel", 6))
        base.rect(cx - 3, 12, cx + 2, 18, rc("steel", 5))
        base.vline(cx - 1, 12, 17, rc("steel", 6))
        base.px(cx, 13, rc("yellow", 4))  # Brass gorget rivet
        base.frame(cx - 5, 11, cx + 4, 16, rc("steel", 0))
        # Tassets & greaves (y=18..25)
        base.rect(cx - 3, 18, cx - 1, 25, rc("ibushi", 4))
        base.rect(cx + 1, 18, cx + 3, 25, rc("ibushi", 3))
        base.vline(cx - 4, 18, 25, rc("steel", 0))
        base.vline(cx + 4, 18, 25, rc("steel", 0))
        base.hline(cx - 3, cx + 3, 25, rc("steel", 0))
        # Grounded broadsword scabbard planted in front (x=cx-1..cx, y=15..26)
        base.hline(cx - 3, cx + 2, 15, rc("yellow", 4))
        base.vline(cx - 1, 16, 26, rc("cha", 2))
        base.vline(cx, 16, 26, rc("steel", 5))

    # Animate mollusk tentacles wriggling from sword-scabbard throats & visor glints!
    # Keep animations strictly inside y=9..21 across all 3 columns:
    # Actually let's check which cells change: visor is y=9 (row 0), scabbard throat is y=14..18 (rows 0 & 1).
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        for idx_k, cx in enumerate(centers):
            local_f = (fi + idx_k * 3) % nf
            # Visor bioluminescent mollusk eye gleam (y=9 -> row 0)
            if local_f in (1, 2, 3):
                cv.px(cx - 1 + (local_f % 2), 9, rc("orange", 5 if local_f == 2 else 3))
            # Soft coral-pink mollusk tentacles curling out of gorget / scabbard mouth (y=14..18)
            sway = (-1, 0, 1, 1, 0, -1, -1, 0)[local_f]
            tx = cx + sway
            cv.px(cx, 14, rc("pink", 3))
            cv.px(tx, 16, rc("pink", 4))
            cv.px(tx + (1 if sway >= 0 else -1), 17, rc("pink", 5))
            if local_f in (2, 3, 6):
                cv.px(cx - 2, 16 + (local_f % 2), rc("rooftile", 4))
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-living-armor-alcove",
        frames,
        {(0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1)},
    )
    return frames


def build_treasure_bug_coffer() -> list[Canvas]:
    """4. `bd-v7-kit-treasure-bug-coffer` (`2x2` = `32x32`px, `12f`)."""
    w, h, nf = 32, 32, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 16, 26, 12, 4.5)
    # Spilled static coins & goblet on bottom-left flagstone shadow (x=3..8, y=25..28)
    base.px(4, 27, rc("yellow", 4))
    base.px(5, 27, rc("yellow", 5))
    base.px(6, 28, rc("yellow", 3))

    # Open arched lid tilted back (x=5..26, y=5..15)
    for y in range(5, 15):
        inset = 2 if y == 5 else (1 if y == 6 else 0)
        base.hline(5 + inset, 26 - inset, y, rc("darkwood", 3 if y < 10 else 1))
    # Velvet-lined inner lid cavity (x=7..24, y=8..14)
    base.rect(7, 8, 24, 14, rc("maple", 1))
    base.hline(7, 24, 8, rc("aka", 3))
    # Iron & brass straps on arched lid
    for sx in (6, 15, 25):
        base.vline(sx, 6, 14, rc("steel", 4))
    base.frame(5, 6, 26, 14, rc("wood", 0))
    base.hline(7, 24, 5, rc("wood", 4))

    # Lower heavy oak chest body (x=5..26, y=15..27)
    fill_wood_planks(base, 5, 15, 26, 27, ramp="wood", base=4, plank_size=4)
    for sx in (6, 25):
        base.vline(sx, 15, 27, rc("steel", 3))
        base.vline(sx + (1 if sx == 6 else -1), 15, 27, rc("steel", 5))
    # Front golden lockplate
    base.rect(14, 19, 17, 23, rc("yellow", 4))
    base.frame(13, 18, 18, 24, rc("wood", 0))
    base.px(15, 21, rc("ink", 0))

    # Overflowing mound of gold coins & jewel clusters inside chest mouth (x=7..24, y=12..18)
    for y in range(12, 19):
        for x in range(7, 25):
            if y == 12 and (x < 10 or x > 21):
                continue
            hv = hash2d(x, y, 73) % 5
            base.px(x, y, rc("yellow", 3 + (hv % 3)))
    # Gemstones tucked into gold mound
    base.rect(10, 14, 11, 15, rc("red", 4))
    base.px(10, 14, rc("pink", 5))
    base.rect(20, 13, 21, 14, rc("teal", 4))
    base.px(20, 13, rc("teal", 5))
    base.hline(6, 25, 18, rc("yellow", 5))

    # Animate mimic treasure-bugs (coin-carapace scarabs & gem-beetle legs + glints)
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        # Bug 1 (left gold-scarab around x=11..14, y=13..17)
        lift1 = -1 if fi in (2, 3, 4, 5) else 0
        leg_phase = fi % 4
        # Jointed golden-brown insect legs twitching over front chest rim (y=16..19)
        for li, lx in enumerate((10, 12, 14)):
            dy_leg = (li + leg_phase) % 2
            cv.px(lx, 17 + dy_leg, rc("cha", 1))
            cv.px(lx, 18 + dy_leg, rc("yellow", 4))
        # Raised shiny gold coin-shell carapace
        cv.rect(11, 14 + lift1, 13, 15 + lift1, rc("yellow", 5))
        cv.px(11, 14 + lift1, rc("white", 6))

        # Bug 2 (right emerald-jewel beetle around x=18..22, y=12..17)
        lift2 = -1 if fi in (7, 8, 9, 10) else 0
        for li, lx in enumerate((18, 20, 22)):
            dy_leg = (li + leg_phase + 1) % 2
            cv.px(lx, 16 + dy_leg, rc("cha", 1))
            cv.px(lx, 17 + dy_leg, rc("teal", 4))
        cv.rect(19, 13 + lift2, 21, 14 + lift2, rc("teal", 5))
        cv.px(19, 13 + lift2, rc("white", 6))

        # Crisp treasure sparkle glints
        if fi in (1, 2):
            draw_sparkle(cv, 9, 13, 2 if fi == 1 else 1)
        elif fi in (6, 7):
            draw_sparkle(cv, 22, 12, 2 if fi == 6 else 1, arm=rc("teal", 5))
        elif fi == 10:
            draw_sparkle(cv, 16, 12, 2)

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-treasure-bug-coffer",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


def build_walking_mushroom_patch() -> list[Canvas]:
    """5. `bd-v7-kit-walking-mushroom-patch` (`2x2` = `32x32`px, `8f`)."""
    w, h, nf = 32, 32, 8
    base = Canvas(w, h)

    # Damp mossy dungeon soil patch & static mini-toadstool cluster (x=2..29, y=18..30)
    draw_ground_shadow(base, 16, 24, 13, 6)
    for y in range(19, 30):
        for x in range(3, 29):
            d = ((x - 15.5) / 13.0) ** 2 + ((y - 24.5) / 5.5) ** 2
            if d <= 1.0:
                hv = hash2d(x, y, 88) % 5
                if hv == 0:
                    c = rc("moss", 3)
                elif hv == 1:
                    c = rc("foliage", 2)
                else:
                    c = rc("soil", 2 + (hv % 2))
                base.px(x, y, c)
    # Tiny static mushroom sprout at front-left (x=5..8, y=24..28)
    base.rect(6, 26, 7, 28, rc("cream", 4))
    base.ellipse(6.5, 25, 2.2, 1.4, rc("pink", 4))
    base.px(6, 24, rc("white", 6))

    def _draw_walker_shroom(
        cv: Canvas,
        cx: int,
        foot_y: int,
        cap_rx: float,
        cap_ry: float,
        stem_w: int,
        stem_h: int,
        cap_ramp: str,
        bob: int,
        step: int,
    ) -> None:
        sy_top = foot_y - stem_h + bob
        # Stubby alternating walking feet
        lf_y = foot_y + (-1 if step == 0 else 0)
        rf_y = foot_y + (-1 if step == 1 else 0)
        cv.rect(cx - stem_w, lf_y - 1, cx - 1, lf_y, rc("kinari", 3))
        cv.hline(cx - stem_w, cx - 1, lf_y + 1, rc("wood", 0))
        cv.rect(cx + 1, rf_y - 1, cx + stem_w, rf_y, rc("kinari", 2))
        cv.hline(cx + 1, cx + stem_w, rf_y + 1, rc("wood", 0))

        # Plump cream stem-torso with tiny squinting eyes
        cv.rect(cx - stem_w, sy_top, cx + stem_w, foot_y - 1 + bob, rc("cream", 5))
        cv.vline(cx + stem_w, sy_top, foot_y - 1 + bob, rc("cream", 3))
        cv.vline(cx - stem_w - 1, sy_top, foot_y - 1 + bob, rc("wood", 0))
        cv.vline(cx + stem_w + 1, sy_top, foot_y - 1 + bob, rc("wood", 0))
        cv.px(cx - 1, sy_top + 2, rc("wood", 1))
        cv.px(cx + 2, sy_top + 2, rc("wood", 1))

        # Spotted 3/4 mushroom cap dome
        cy_cap = sy_top - 1
        for y in range(int(cy_cap - cap_ry - 1), int(cy_cap + cap_ry + 1) + 1):
            for x in range(int(cx - cap_rx - 1), int(cx + cap_rx + 1) + 1):
                d = ((x - cx) / cap_rx) ** 2 + ((y - cy_cap) / cap_ry) ** 2
                if d <= 1.0:
                    if d > 0.78:
                        c = rc(cap_ramp, 0)
                    elif (x - cx) + (y - cy_cap) < -1.5:
                        c = rc(cap_ramp, 5)
                    elif (x - cx) > 1.5 or (y - cy_cap) > 1.0:
                        c = rc(cap_ramp, 2)
                    else:
                        c = rc(cap_ramp, 4)
                    cv.px(x, y, c)
        # Cream spots on cap
        for spx, spy in ((-3, -2), (2, -2), (0, 0), (-4, 1), (3, 1)):
            if abs(spx) < cap_rx - 1.5 and abs(spy) < cap_ry - 1.0:
                cv.px(cx + spx, int(cy_cap + spy), rc("cream", 6))

    frames: list[Canvas] = []
    bobs_a = (0, -1, -2, -1, 0, -1, -2, -1)
    bobs_b = (-1, 0, -1, -2, -1, 0, -1, -2)
    for fi in range(nf):
        cv = base.clone()
        # Back-left giant crimson walking mushroom
        _draw_walker_shroom(
            cv, cx=11, foot_y=21, cap_rx=6.8, cap_ry=4.5,
            stem_w=3, stem_h=5, cap_ramp="red",
            bob=bobs_a[fi], step=(fi // 2) % 2,
        )
        # Front-right golden cap walking mushroom
        _draw_walker_shroom(
            cv, cx=22, foot_y=26, cap_rx=5.6, cap_ry=3.8,
            stem_w=2, stem_h=4, cap_ramp="yellow",
            bob=bobs_b[fi], step=((fi + 2) // 2) % 2,
        )
        # Drifting golden spore motes
        sp_y = 6 - (fi % 4)
        cv.px(11 + (1 if fi % 2 else -1), sp_y, rc("yellow", 5))
        cv.px(23, 12 - ((fi + 2) % 4), rc("cream", 6))
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-walking-mushroom-patch",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


def build_carnivore_pitcher_bloom() -> list[Canvas]:
    """6. `bd-v7-kit-carnivore-pitcher-bloom` (`3x3` = `48x48`px, `8f`)."""
    w, h, nf = 48, 48, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 38, 19, 7)
    # Sprawling basal rosette of serrated jungle-dungeon leaves & coiled thorny vines
    leaf_lobes = [
        (13, 36, 7), (35, 36, 7), (24, 40, 6), (11, 28, 5), (37, 28, 5),
    ]
    for lx, ly, lr in leaf_lobes:
        draw_foliage_cluster(base, lx, ly, lr, ramp="foliage", seed=lx * 7 + ly)

    # Coiled tendril vines with thorns on outer cells (static!)
    for vx, vy in ((6, 33), (7, 31), (9, 30), (41, 34), (40, 32), (38, 30)):
        base.disc(vx, vy, 1.3, rc("green", 3))
        base.px(vx, vy - 1, rc("straw", 5))

    # Two smaller side pitcher pods at left (x=8..14, y=22..33) & right (x=34..40, y=23..34)
    for sx, sy in ((11, 28), (37, 29)):
        base.ellipse(sx, sy, 3.4, 5.2, rc("maple", 2))
        base.ellipse(sx - 0.5, sy, 2.4, 4.2, rc("pink", 3))
        base.ellipse(sx, sy - 4, 3.5, 1.6, rc("orange", 4))
        base.ellipse(sx, sy - 4, 2.0, 0.9, rc("ink", 0))
        contour_opaque(base, sx - 5, sy - 7, sx + 5, sy + 7, rc("foliage", 0))

    # Central giant mottled pitcher calyx body (x=16..31, y=16..39)
    for y in range(17, 40):
        t = (y - 17) / 22.0
        rx = 6.2 + 2.2 * math.sin(t * math.pi)
        for x in range(int(23.5 - rx - 1), int(23.5 + rx + 2)):
            dx = (x - 23.5) / max(1.0, rx)
            if abs(dx) <= 1.0:
                if abs(dx) > 0.84 or y == 39:
                    c = rc("maple", 0)
                else:
                    vein = (x + y // 2) % 3 == 0
                    if dx < -0.3:
                        c = rc("pink", 4) if vein else rc("foliage", 5)
                    elif dx < 0.35:
                        c = rc("pink", 3) if vein else rc("green", 3)
                    else:
                        c = rc("maple", 2) if vein else rc("foliage", 1)
                base.px(x, y, c)

    # Ribbed striped peristome collar (cx=23.5, cy=16.5, rx=7.2, ry=3.2 — strictly inside x=16..31!)
    base.ellipse(23.5, 16.5, 7.2, 3.3, rc("maple", 0))
    for x in range(17, 31):
        stripe = rc("orange", 4) if (x % 2 == 0) else rc("aka", 3)
        for y in range(14, 20):
            if ((x - 23.5) / 6.5) ** 2 + ((y - 16.5) / 2.6) ** 2 <= 1.0:
                base.px(x, y, stripe)
    # Glistening golden nectar pool inside throat (x=19..28, y=15..18)
    base.ellipse(23.5, 16.5, 4.6, 1.6, rc("yellow", 4))
    base.ellipse(23.0, 16.3, 3.0, 1.0, rc("orange", 3))

    # Animate ONLY cells (1,0) and (1,1) (x=16..31, y=0..31): hood leaf jaw + sweet nectar vapor!
    frames: list[Canvas] = []
    jaw_open = (0, 1, 2, 2, 1, 0, -1, 0)
    for fi in range(nf):
        cv = base.clone()
        dy_hood = -jaw_open[fi]
        hy = 10 + dy_hood

        # Overarching veined hood-petal leaf (x=17..30, y=5..15)
        cv.ellipse(23.5, hy, 6.2, 3.8, rc("foliage", 0))
        cv.ellipse(23.5, hy, 5.2, 2.9, rc("green", 4))
        cv.ellipse(22.8, hy - 0.6, 3.4, 1.7, rc("foliage", 6))
        # Pale nectar-fang teeth under hood rim
        for tx in (19, 22, 25, 28):
            cv.px(tx, int(hy + 3), rc("cream", 6))

        # Bubbling nectar droplet & rising pink-gold sweet lure vapor (x=18..29, y=2..16)
        if fi % 2 == 0:
            cv.px(22 + (fi % 4), 16, rc("yellow", 5))
        for m_i, mx0 in enumerate((20, 26)):
            prog = ((fi / nf) + m_i * 0.5) % 1.0
            my = int(round(14 - prog * 11))
            mx = mx0 + (1 if (fi + m_i) % 3 == 0 else 0)
            if 2 <= my <= 14 and 17 <= mx <= 30:
                cv.px(mx, my, rc("pink", 5) if prog > 0.4 else rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-carnivore-pitcher-bloom", frames, {(1, 0), (1, 1)})
    return frames


def build_labyrinth_revival_shrine() -> list[Canvas]:
    """7. `bd-v7-kit-labyrinth-revival-shrine` (`3x3` = `48x48`px, `12f`)."""
    w, h, nf = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 39, 20, 6.5)
    # Stepped octagonal sanctuary stone dais (x=4..43, y=29..45)
    fill_stone_top(base, 4, 32, 43, 43, ramp="stone", base=4, slab_w=7, slab_h=4)
    base.hline(4, 43, 44, rc("stone", 1))
    base.hline(5, 42, 45, rc("stone", 0))
    fill_stone_top(base, 9, 28, 38, 38, ramp="concrete", base=5, slab_w=6, slab_h=4)
    # Subtle sacred teal rune inlays on inner step corners (static!)
    for rx, ry in ((12, 35), (35, 35), (12, 30), (35, 30)):
        base.px(rx, ry, rc("glass", 5))
        base.px(rx + 1, ry, rc("teal", 4))
    scatter_moss(base, 5, 33, 42, 43, density=8, seed=105)

    # Guardian angel marble statue wings (extending gracefully into (0,0)/(2,0)/(0,1)/(2,1), static!)
    left_wing = [(20, 11), (10, 6), (8, 13), (12, 20), (19, 19)]
    right_wing = [(27, 11), (37, 6), (39, 13), (35, 20), (28, 19)]
    base.poly(left_wing, rc("coolwhite", 4))
    base.poly(right_wing, rc("coolwhite", 3))
    base.line(20, 11, 10, 6, rc("white", 6))
    base.line(27, 11, 37, 6, rc("coolwhite", 5))
    # Feather tier grooves
    for wy in (11, 15, 18):
        base.hline(11, 18, wy, rc("coolwhite", 2))
        base.hline(29, 36, wy, rc("coolwhite", 1))
    contour_opaque(base, 7, 5, 40, 21, rc("stone", 0))

    # Angel statue draped robes, hooded head & stone pedestal basin (x=18..29, y=4..32)
    _draw_shaded_cylinder(base, 23, 11, 29, 4, "white")
    # Serene hooded head (x=20..26, y=4..10)
    base.ellipse(23, 7, 3.2, 3.4, rc("white", 5))
    base.px(22, 5, rc("white", 6))
    base.hline(22, 24, 8, rc("stone", 2))
    contour_opaque(base, 19, 3, 27, 11, rc("stone", 0))

    # Carved stone revival brazier basin held at waist/front (x=17..30, y=24..33)
    base.rect(20, 27, 27, 33, rc("concrete", 4))
    base.frame(20, 27, 27, 33, rc("stone", 0))
    base.ellipse(23.5, 25.5, 6.0, 2.5, rc("stone", 0))
    base.ellipse(23.5, 25.5, 5.0, 1.8, rc("white", 5))
    base.ellipse(23.5, 25.5, 3.6, 1.1, rc("glass", 5))

    # Animate ONLY (1,0) and (1,1) (x=16..31, y=0..31): white-azure soul revival flame + halo glint!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        # Sacred luminous white-azure revival flame rising from basin (cx=23, base_y=25 -> y=14..25)
        draw_flame(cv, cx=23, base_y=25, width=7, height=10, frame_idx=fi, n_frames=nf, style="azure", seed=77)
        # Pure white inner soul core
        cv.vline(23, 21, 25, rc("white", 6))
        cv.vline(24, 22, 25, rc("white", 6))
        # Ascending soul motes & gentle halo star above angel crown (x=18..29, y=1..14)
        prog = fi / nf
        my = int(round(13 - prog * 10))
        mx = 23 + int(round(math.sin(2.0 * math.pi * prog) * 2.0))
        if 1 <= my <= 13:
            cv.px(mx, my, rc("white", 6))
        if fi in (0, 6):
            draw_sparkle(cv, 23, 2, 2, core=rc("white", 6), arm=rc("glass", 6))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-labyrinth-revival-shrine", frames, {(1, 0), (1, 1)})
    return frames


def build_golem_vegetable_garden() -> list[Canvas]:
    """8. `bd-v7-kit-golem-vegetable-garden` (`3x2` = `48x32`px, `8f`)."""
    w, h, nf = 48, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 25, 21, 5.5)
    # Slumbering stone golem's tucked boulder shoulders & carapace rim (x=4..42, y=6..29)
    # Back-right boulder shoulder & mossy rim
    base.ellipse(36, 20, 6.5, 6.0, rc("flagstone", 3))
    base.ellipse(35, 19, 5.2, 4.6, rc("stone", 4))
    contour_opaque(base, 29, 13, 43, 27, rc("stone", 0))

    # Wide flat stone-rimmed garden carapace on golem's back (x=11..38, y=6..24)
    for y in range(6, 25):
        for x in range(11, 39):
            d = ((x - 24.5) / 14.0) ** 2 + ((y - 15.0) / 9.2) ** 2
            if d <= 1.0:
                if d > 0.84:
                    c = rc("stone", 0)
                elif d > 0.65:
                    c = rc("stone", 5 if (x + y) < 38 else 3)
                else:
                    # Rich dark tilled soil furrows inside carapace!
                    furrow = (y % 4 == 0)
                    c = rc("soil", 1 if furrow else (3 if (x + y) % 3 == 0 else 2))
                base.px(x, y, c)

    # Slumbering golem stone head tucked at front-left (cell 0,1: x=4..15, y=16..29)
    fill_ashlar(base, 4, 17, 15, 28, ramp="stone", base=4, course_h=4, block_w=6)
    base.hline(5, 14, 17, rc("stone", 6))
    # Carved ancient brow & recessed eye visor slot (x=6..13, y=22..24)
    base.hline(6, 13, 21, rc("stone", 5))
    base.rect(6, 22, 13, 23, rc("ink", 0))
    scatter_moss(base, 4, 16, 16, 27, density=5, seed=42)

    # Fresh cabbages in upper furrow (x=16..33, y=8..14)
    for cx_cab in (18, 25, 31):
        base.disc(cx_cab, 11, 3.0, rc("foliage", 1))
        base.disc(cx_cab, 11, 2.3, rc("foliage", 4))
        base.disc(cx_cab - 0.5, 10.5, 1.4, rc("green", 5))
        base.px(cx_cab - 1, 10, rc("foliage", 6))

    # Plump orange carrots peeking from lower soil furrow (x=18..34, y=16..20)
    for cx_car in (19, 24, 29, 34):
        base.rect(cx_car, 17, cx_car + 1, 19, rc("orange", 4))
        base.px(cx_car, 17, rc("orange", 5))
        base.px(cx_car, 15, rc("foliage", 5))
        base.px(cx_car - 1, 16, rc("green", 4))
        base.px(cx_car + 1, 16, rc("foliage", 4))

    # Small wooden watering bucket at bottom-right (cell 2,1: x=39..45, y=22..29)
    _draw_shaded_cylinder(base, 42, 23, 28, 3, "wood")
    base.ellipse(42, 23, 3, 1.3, rc("glass", 5))
    base.ring_ellipse(42, 23, 3.2, 1.5, 0.9, rc("wood", 0))

    # Animate ONLY golem rune-eyes breathing in (0,1) + dewdrop shimmer on cabbages in (1,0)!
    frames: list[Canvas] = []
    eye_levels = (1, 2, 3, 5, 5, 3, 2, 1)
    for fi in range(nf):
        cv = base.clone()
        el = eye_levels[fi]
        # Golem rune eyes in (0,1) (x=7..12, y=22..23)
        cv.px(8, 22, rc("teal", el))
        cv.px(11, 22, rc("teal", el))
        if el >= 4:
            cv.px(9, 20, rc("glass", 5))  # Forehead rune pulse in (0,1)
        # Dewdrop glint on cabbages in (1,0) (x=17..30, y=8..14)
        if fi in (1, 2):
            cv.px(18, 9, rc("white", 6))
        elif fi in (5, 6):
            cv.px(25, 9, rc("white", 6))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-golem-vegetable-garden", frames, {(0, 1), (1, 0)})
    return frames


def build_slime_drying_rack() -> list[Canvas]:
    """9. `bd-v7-kit-slime-drying-rack` (`2x2` = `32x32`px, `8f`)."""
    w, h, nf = 32, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 16, 27, 13, 3.5)
    # Wooden catch-tub on bottom-left (x=6..15, y=23..28) & herb basket on bottom-right
    _draw_shaded_cylinder(base, 11, 24, 28, 4, "cedar")
    base.ellipse(11, 24, 4, 1.6, rc("glass", 5))
    base.ring_ellipse(11, 24, 4.2, 1.8, 0.9, rc("wood", 0))

    base.rect(20, 24, 25, 28, rc("straw", 3))
    base.frame(19, 24, 26, 28, rc("wood", 0))
    draw_foliage_cluster(base, 22, 23, 2, ramp="foliage", seed=12)

    # Sturdy A-frame camp timber posts & upper crossbar (x=4..27, y=5..28)
    base.line(4, 28, 7, 5, rc("wood", 0))
    base.line(5, 28, 8, 5, rc("wood", 5))
    base.line(10, 28, 8, 6, rc("wood", 2))

    base.line(23, 28, 25, 5, rc("wood", 4))
    base.line(24, 28, 26, 5, rc("wood", 0))
    base.line(28, 28, 25, 6, rc("wood", 2))

    # Top horizontal drying pole (x=4..28, y=6..7)
    base.hline(4, 28, 6, rc("cedar", 5))
    base.hline(4, 28, 7, rc("wood", 1))
    # Rope lashings
    base.rect(6, 5, 8, 7, rc("straw", 5))
    base.rect(24, 5, 26, 7, rc("straw", 5))

    # Static bundled green dungeon herbs hanging at right end (x=21..23, y=8..15)
    base.vline(22, 8, 10, rc("straw", 4))
    base.rect(21, 10, 23, 14, rc("foliage", 4))
    base.px(21, 11, rc("foliage", 6))

    # Animate hanging pink & sky-blue translucent-look gelatinous slime noodles + dripping drop!
    frames: list[Canvas] = []
    sways = (0, 1, 1, 0, -1, -1, 0, 0)
    for fi in range(nf):
        cv = base.clone()
        sw = sways[fi]

        # Pink slime noodle sheet 1 (x=9..13, y=6..20)
        for sx_i, x0 in enumerate(range(9, 14)):
            length = 12 + (sx_i % 2)
            for dy in range(length):
                y = 6 + dy
                dx = sw if dy > 6 else 0
                c = rc("white", 6) if (dy in (2, 7) and sx_i in (1, 3)) else rc("pink", 4 if sx_i % 2 == 0 else 3)
                if dy == length - 1:
                    c = rc("pink", 5)
                cv.px(x0 + dx, y, c)

        # Sky-blue slime noodle sheet 2 (x=15..19, y=6..20)
        for sx_i, x0 in enumerate(range(15, 20)):
            length = 11 + ((sx_i + 1) % 2)
            for dy in range(length):
                y = 6 + dy
                dx = sw if dy > 5 else 0
                c = rc("coolwhite", 5) if (dy in (2, 6) and sx_i in (0, 2)) else rc("glass", 5 if sx_i % 2 == 0 else 4)
                if dy == length - 1:
                    c = rc("glass", 6)
                cv.px(x0 + dx, y, c)

        # Gelatinous droplet forming & falling into wooden catch-tub at x=11, y=19..24
        drop_y = 19 + (fi % 6)
        if drop_y < 24:
            cv.px(11, drop_y, rc("pink", 5))
        else:
            # Tiny splash ring in catch-tub
            cv.px(10, 24, rc("white", 6))
            cv.px(12, 24, rc("white", 6))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-slime-drying-rack",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1)},
    )
    return frames


def build_underground_ferry_dock() -> list[Canvas]:
    """10. `bd-v7-kit-underground-ferry-dock` (`3x2` = `48x32`px, `8f`)."""
    w, h, nf = 48, 32, 8
    base = Canvas(w, h)

    # Left side (cells 0,0 & 0,1 + edge of 1,1): stone pier & descending steps (x=2..21, y=6..30)
    fill_stone_top(base, 2, 10, 15, 26, ramp="stone", base=5, slab_w=6, slab_h=4)
    fill_ashlar(base, 2, 26, 15, 30, ramp="ibushi", base=2, course_h=3, block_w=5)
    # 3 descending stone steps into the underground lake (x=15..20, y=13..28)
    for st_i, sx in enumerate((15, 17, 19)):
        base.rect(sx, 12 + st_i * 2, sx + 1, 26 + st_i, rc("stone", 4 - st_i))
        base.vline(sx + 1, 12 + st_i * 2, 26 + st_i, rc("stone", 1))
    scatter_moss(base, 3, 11, 15, 26, density=6, seed=91)

    # Heavy iron mooring bollard & rope coil on stone pier (x=10..14, y=19..25, cell 0,1 static!)
    base.rect(11, 20, 13, 24, rc("kuro", 2))
    base.hline(10, 14, 20, rc("steel", 5))
    base.frame(10, 19, 14, 25, rc("kuro", 0))
    # Stone pier post at back-left (x=5..9, y=5..17, cell 0,0 static!)
    _draw_shaded_cylinder(base, 7, 6, 17, 2, "stone")
    base.hline(5, 9, 6, rc("stone", 6))
    base.rect(6, 3, 8, 5, rc("yellow", 4))
    base.frame(5, 2, 9, 6, rc("kuro", 0))

    # Right half subterranean dark lake water bed (x=20..46, y=10..30)
    for y in range(10, 31):
        for x in range(20, 46):
            d = ((x - 33.0) / 14.0) ** 2 + ((y - 20.5) / 10.5) ** 2
            if d <= 1.0:
                c = rc("navy", 0 if d < 0.6 else 1)
                if (x + y) % 5 == 0:
                    c = rc("teal", 1)
                base.px(x, y, c)

    # Mooring rope from pier edge into cell (1,1)
    base.line(14, 22, 15, 22, rc("straw", 4))

    def _draw_skiff(cv: Canvas, bob_y: int, lantern_bright: bool) -> None:
        # Mooring rope slack in (1,1)
        cv.line(16, 22, 24, 19 + bob_y, rc("straw", 4))
        # Wooden rowboat hull (x=23..44, y=13..25 + bob_y)
        hy = 19 + bob_y
        for y in range(hy - 4, hy + 6):
            ry = (y - hy) / 5.0
            rx = 10.5 * math.sqrt(max(0.15, 1.0 - ry * ry * 0.7))
            for x in range(int(33.5 - rx), int(33.5 + rx) + 1):
                if y == hy - 4 or y == hy + 5 or x <= int(33.5 - rx) or x >= int(33.5 + rx):
                    cv.px(x, y, rc("wood", 0))
                elif y < hy:
                    # Boat interior darkwood ribs & bench planks
                    cv.px(x, y, rc("cedar", 4) if x in (29, 37) else rc("darkwood", 2))
                else:
                    # Sunlit wood hull planks
                    cv.px(x, y, rc("wood", 5 if y == hy else 3))
        # Wooden oar resting diagonally inside skiff
        cv.line(27, hy - 1, 38, hy - 2, rc("cedar", 6))
        # Curved iron bow lantern hook at right prow (x=41..44, y=7..15 + bob_y)
        ly = 9 + bob_y
        cv.vline(42, ly, hy - 3, rc("kuro", 1))
        cv.hline(40, 42, ly, rc("kuro", 1))
        # Hanging warm lantern
        cv.rect(39, ly + 1, 41, ly + 4, rc("yellow", 5 if lantern_bright else 4))
        cv.px(40, ly + 2, rc("white", 6) if lantern_bright else rc("orange", 4))
        cv.frame(38, ly + 1, 42, ly + 5, rc("kuro", 0))

    # Animate ONLY (1,0), (2,0), (1,1), (2,1) — pier cells (0,0) and (0,1) stay 100% static!
    frames: list[Canvas] = []
    bobs = (0, 0, -1, -1, 0, 0, 1, 0)
    for fi in range(nf):
        cv = base.clone()
        by = bobs[fi]
        # Water ripples & warm golden lantern reflections in (1,1) & (2,1)
        for rx_rip, ry_rip in ((22, 26), (28, 28), (36, 27), (41, 26)):
            shift = (fi + rx_rip) % 4
            if shift < 2:
                cv.hline(rx_rip, rx_rip + 2, ry_rip, rc("teal", 3))
        cv.hline(38 + (fi % 2), 41, 27, rc("yellow", 3))

        _draw_skiff(cv, bob_y=by, lantern_bright=(fi % 2 == 0))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-underground-ferry-dock", frames, {(1, 0), (2, 0), (1, 1), (2, 1)})
    return frames


def build_mandrake_pot_crate() -> list[Canvas]:
    """11. `bd-v7-kit-mandrake-pot-crate` (`2x2` = `32x32`px, `8f`)."""
    w, h, nf = 32, 32, 8
    base = Canvas(w, h)

    draw_ground_shadow(base, 16, 27, 13, 3.8)
    # Slatted wooden apothecary crate (x=4..26, y=16..28)
    fill_wood_planks(base, 4, 16, 26, 28, ramp="wood", base=4, plank_size=4)
    # Dark gaps between slats & steel corner brackets
    base.hline(6, 24, 21, rc("darkwood", 1))
    for cx_br in (4, 25):
        base.rect(cx_br, 16, cx_br + 1, 18, rc("steel", 4))
        base.rect(cx_br, 26, cx_br + 1, 28, rc("steel", 3))
    # Packing straw spilling over top crate rim (x=5..25, y=15..17)
    for x in range(5, 26):
        if (x * 3) % 4 != 0:
            base.px(x, 15, rc("straw", 5 if x % 2 == 0 else 4))

    # Terracotta clay pot nestled in crate left-center (x=8..18, y=12..17)
    base.rect(8, 12, 18, 14, rc("rooftile", 4))
    base.hline(8, 18, 12, rc("rooftile", 5))
    base.rect(9, 15, 17, 16, rc("brick", 3))
    base.frame(7, 12, 19, 16, rc("brick", 0))
    base.hline(9, 17, 12, rc("soil", 1))

    # Second smaller capped clay jar at back-right of crate (x=20..25, y=12..16)
    base.rect(20, 12, 24, 15, rc("brick", 4))
    base.hline(20, 24, 11, rc("straw", 4))
    base.frame(19, 11, 25, 16, rc("brick", 0))

    # Padded protective earmuffs hanging on front-right corner of crate (x=19..28, y=19..27)!
    # Steel arched headband
    base.hline(21, 26, 19, rc("steel", 5))
    base.vline(20, 20, 23, rc("steel", 4))
    base.vline(27, 20, 23, rc("steel", 4))
    # Fluffy leather-and-wool ear cups
    for ex in (20, 26):
        base.rect(ex - 1, 23, ex + 1, 26, rc("cha", 4))
        base.vline(ex, 23, 26, rc("cream", 5))
        base.frame(ex - 2, 22, ex + 2, 27, rc("cha", 0))

    # Animate trembling bound root-herb & rustling leaf rosette in (0,0) and (1,0)!
    # Notice y=0..15 is rows 0 ONLY! Let's keep crate & earmuffs in (0,1)/(1,1) (y=16..31) 100% STATIC!
    frames: list[Canvas] = []
    jitters = (-1, 1, 0, -1, 1, 0, -1, 1)
    for fi in range(nf):
        cv = base.clone()
        jx = jitters[fi]
        rcx = 13 + jx

        # Plump pale root-shoulders bound with twine peeking out of pot (y=9..12, strictly <= 15!)
        cv.rect(rcx - 3, 9, rcx + 3, 12, rc("cream", 4))
        cv.vline(rcx - 2, 9, 11, rc("cream", 6))
        cv.hline(rcx - 3, rcx + 3, 11, rc("straw", 3))  # Twine wrap
        cv.px(rcx - 1, 10, rc("wood", 1))  # Squinting root eye
        cv.px(rcx + 2, 10, rc("wood", 1))
        cv.vline(rcx - 4, 9, 12, rc("wood", 0))
        cv.vline(rcx + 4, 9, 12, rc("wood", 0))

        # Lush serrated green leaf crown trembling above root (y=3..9)
        draw_foliage_cluster(cv, rcx, 6, 4, ramp="foliage", seed=51 + (fi % 2))

        # Tiny acoustic vibration ticks on alternating frames (strictly y <= 14!)
        if fi % 2 == 0:
            cv.px(6, 8, rc("white", 6))
            cv.px(5, 9, rc("yellow", 5))
            cv.px(20, 7, rc("white", 6))
            cv.px(21, 8, rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-mandrake-pot-crate", frames, {(0, 0), (1, 0)})
    return frames


# ==============================================================================
# AXIS 6 — Vertical Great-Chasm Expedition & Dark Gothic Citadel (Kits 12..22)
# ==============================================================================


def build_chasm_gondola_winch() -> list[Canvas]:
    """12. `bd-v7-kit-chasm-gondola-winch` (`3x4` = `48x64`px, `12f`)."""
    w, h, nf = 48, 64, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 57, 20, 5)
    # Stone cliffhead landing platform & side piers (left x=4..14, right x=33..43, y=30..60)
    fill_ashlar(base, 4, 30, 14, 60, ramp="stone", base=3, course_h=5, block_w=6)
    fill_ashlar(base, 33, 30, 43, 60, ramp="stone", base=3, course_h=5, block_w=6)
    fill_stone_top(base, 3, 28, 15, 32, ramp="stone", base=5, slab_w=6, slab_h=3)
    fill_stone_top(base, 32, 28, 44, 32, ramp="stone", base=5, slab_w=6, slab_h=3)
    scatter_moss(base, 4, 34, 14, 59, density=7, seed=11)
    scatter_moss(base, 33, 34, 43, 59, density=7, seed=22)

    # Dark abyssal shaft void between piers (x=15..32, y=32..59)
    base.rect(15, 32, 32, 59, rc("ink", 0))
    base.hline(15, 32, 59, rc("stone", 1))

    # Riveted steel gantry uprights & overhead crossbeam (x=6..41, y=5..30)
    for ux in (8, 39):
        base.rect(ux - 2, 8, ux + 2, 28, rc("steel", 3))
        base.vline(ux - 1, 8, 28, rc("steel", 5))
        base.frame(ux - 2, 8, ux + 2, 28, rc("steel", 0))
    # Overhead riveted steel girder beam (x=5..42, y=6..12)
    base.rect(5, 6, 42, 12, rc("steel", 3))
    base.hline(6, 41, 7, rc("steel", 6))
    base.frame(5, 6, 42, 12, rc("steel", 0))
    for rx in range(8, 41, 4):
        base.px(rx, 9, rc("steel", 5))

    # Copper-and-iron steam winch boiler mounted on right gantry (x=34..42, y=15..27 -> cell 2,0 & 2,1)
    _draw_shaded_cylinder(base, 38, 16, 26, 4, "cha")
    base.hline(35, 41, 16, rc("rooftile", 5))
    base.hline(35, 41, 21, rc("steel", 4))
    # Brass steam exhaust nozzle at top of boiler (x=37..39, y=13..15)
    base.rect(37, 13, 39, 15, rc("yellow", 4))

    def _draw_cog_and_cage(cv: Canvas, fi: int) -> None:
        # Central overhead iron cogwheel & pulley in (1,0) (cx=23, cy=10, r=6, strictly x=16..31)
        cv.disc(23, 10, 6.2, rc("steel", 0))
        cv.disc(23, 10, 5.0, rc("ibushi", 3))
        cv.ring_ellipse(23, 10, 5.2, 5.2, 1.4, rc("steel", 5))
        ang0 = (fi % 4) * (math.pi / 8.0)
        for s_i in range(4):
            a = ang0 + s_i * (math.pi / 2.0)
            cv.line(
                int(round(23 - math.cos(a) * 4)),
                int(round(10 - math.sin(a) * 4)),
                int(round(23 + math.cos(a) * 4)),
                int(round(10 + math.sin(a) * 4)),
                rc("steel", 5),
            )
        cv.disc(23, 10, 1.6, rc("yellow", 4))

        # Gently bobbing iron gondola cage in center shaft (x=17..30, y=22..55 -> strictly x=16..31!)
        bob = (0, 0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0)[fi]
        cy_top = 24 + bob
        # Twin suspension chains from pulley down to cage roof
        for ch_x in (20, 27):
            for ch_y in range(16, cy_top):
                cv.px(ch_x, ch_y, rc("steel", 5 if (ch_y + bob) % 2 == 0 else 2))

        # Domed cage roof & warm amber expedition beacon
        cv.rect(18, cy_top, 29, cy_top + 3, rc("ibushi", 4))
        cv.hline(19, 28, cy_top, rc("steel", 6))
        cv.frame(17, cy_top, 30, cy_top + 3, rc("kuro", 0))
        # Beacon lamp on cage roof
        lamp_lit = fi % 3 != 0
        cv.rect(22, cy_top - 3, 25, cy_top - 1, rc("yellow", 5 if lamp_lit else 3))
        if lamp_lit:
            cv.px(23, cy_top - 2, rc("white", 6))

        # Gondola iron bar body & wooden floor (y = cy_top+4 .. cy_top+26)
        cv.rect(18, cy_top + 4, 29, cy_top + 25, rc("ink", 1))
        for bx in (18, 21, 24, 27, 29):
            cv.vline(bx, cy_top + 4, cy_top + 20, rc("steel", 4 if bx < 25 else 2))
        # Solid lower steel waist-skirt & wood deck
        cv.rect(18, cy_top + 17, 29, cy_top + 25, rc("ibushi", 3))
        cv.hline(18, 29, cy_top + 17, rc("yellow", 4))
        cv.hline(18, 29, cy_top + 24, rc("cedar", 4))
        cv.frame(17, cy_top + 3, 30, cy_top + 26, rc("kuro", 0))

    # Animate (1,0),(2,0),(1,1),(1,2),(1,3); keep left pier (0,0..3) & lower right pier (2,1..3) static!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        _draw_cog_and_cage(cv, fi)
        # Steam puff venting upward from boiler valve in cell (2,0) ONLY (x=35..45, y=2..12)
        p = (fi % 6) / 6.0
        sy = int(round(12 - p * 9))
        sx = 38 + int(round(math.sin(p * math.pi * 2) * 1.5))
        if 2 <= sy <= 12:
            cv.disc(sx, sy, 1.6 if p < 0.6 else 1.1, rc("white", 6 if p < 0.4 else 4))
            if sy + 2 <= 12:
                cv.px(38, sy + 2, rc("coolwhite", 4))
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-chasm-gondola-winch",
        frames,
        {(1, 0), (2, 0), (1, 1), (1, 2), (1, 3)},
    )
    return frames


def build_abyss_luminescent_tree() -> list[Canvas]:
    """13. `bd-v7-kit-abyss-luminescent-tree` (`3x4` = `48x64`px, `12f`)."""
    w, h, nf = 48, 64, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 57, 18, 5)
    # Mossy abyssal crag & glowing root pool at base (x=7..40, y=48..60)
    for y in range(49, 61):
        for x in range(8, 40):
            d = ((x - 24.0) / 16.0) ** 2 + ((y - 55.0) / 5.8) ** 2
            if d <= 1.0:
                c = rc("stone", 2 if d > 0.7 else 3)
                if (x + y) % 4 == 0:
                    c = rc("midori", 2)
                base.px(x, y, c)
    # Small luminescent cyan puddle among roots (x=18..30, y=54..58)
    base.ellipse(24, 56, 6.5, 2.2, rc("teal", 2))
    base.ellipse(24, 56, 4.2, 1.3, rc("teal", 4))
    contour_opaque(base, 7, 48, 41, 61, rc("stone", 0))

    # Gnarled ancient dark-bark trunk & buttress roots (x=14..33, y=24..55)
    trunk_poly = [(20, 24), (27, 24), (30, 44), (35, 53), (28, 54), (24, 49), (19, 54), (13, 53), (18, 43)]
    base.poly(trunk_poly, rc("darkwood", 3))
    for y in range(25, 52):
        base.px(21 + (y % 2), y, rc("wood", 4))
        base.px(22 + (y % 2), y, rc("cedar", 3))
        # Bioluminescent sap vein spiraling up trunk
        vx = 24 + int(round(math.sin(y * 0.28) * 2.0))
        base.px(vx, y, rc("teal", 4 if y % 3 else 5))
    contour_opaque(base, 12, 23, 36, 55, rc("darkwood", 0))

    # Inverted/weeping ancient boughs curving outward then turning downward at tips!
    boughs = [
        [(21, 26), (11, 18), (6, 22), (7, 28)],
        [(26, 26), (36, 18), (41, 22), (40, 28)],
        [(22, 20), (14, 10), (9, 13)],
        [(25, 20), (33, 10), (38, 13)],
    ]
    for pts in boughs:
        for i in range(len(pts) - 1):
            base.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], rc("darkwood", 4))
            base.line(pts[i][0], pts[i][1] + 1, pts[i + 1][0], pts[i + 1][1] + 1, rc("darkwood", 1))

    # Lush inverted teal-emerald bioluminescent canopy clusters (x=4..43, y=4..29)
    canopy_nodes = [
        (24, 11, 8, "midori"), (13, 14, 6, "midori"), (35, 14, 6, "midori"),
        (8, 22, 5, "teal"), (40, 22, 5, "teal"), (24, 19, 6, "teal"),
    ]
    for cx, cy, cr, cramp in canopy_nodes:
        draw_foliage_cluster(base, cx, cy, cr, ramp=cramp, seed=cx * 13 + cy)
    # Bright cyan blossom buds at inverted weeping tips
    drip_tips = [(8, 27), (40, 27), (19, 25), (29, 25)]
    for tx, ty in drip_tips:
        base.px(tx, ty - 1, rc("teal", 5))
        base.px(tx, ty, rc("glass", 6))

    # Animate falling cyan light-droplets & root-pool ripples!
    # Keep top canopy row (0,0),(1,0),(2,0) static except sparkle? Even better: drip_tips start at y=27 (row 1),
    # so rows y=0..15 ((0,0),(1,0),(2,0)) stay 100% STATIC across all 12 frames!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        for d_i, (tx, ty0) in enumerate(drip_tips):
            prog = ((fi / nf) + d_i * 0.25) % 1.0
            end_y = 55 if 18 <= tx <= 30 else 51
            dy = int(round(ty0 + 1 + prog * (end_y - ty0 - 1)))
            if prog < 0.85:
                cv.px(tx, dy, rc("white", 6))
                if dy - 1 >= 16:
                    cv.px(tx, dy - 1, rc("teal", 5))
                if dy - 2 >= 16:
                    cv.px(tx, dy - 2, rc("teal", 3))
            else:
                # Impact ripple ring at base!
                cv.px(tx - 1, end_y, rc("glass", 6))
                cv.px(tx + 1, end_y, rc("glass", 6))
                cv.px(tx, end_y, rc("teal", 5))
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-abyss-luminescent-tree",
        frames,
        {(0, 1), (1, 1), (2, 1), (0, 2), (1, 2), (2, 2), (0, 3), (1, 3), (2, 3)},
    )
    return frames


def build_relic_excavation_crane() -> list[Canvas]:
    """14. `bd-v7-kit-relic-excavation-crane` (`3x3` = `48x48`px, `8f`)."""
    w, h, nf = 48, 48, 8
    base = Canvas(w, h)

    # Excavated dirt mound & dark relic pit at bottom (x=4..43, y=28..45)
    draw_ground_shadow(base, 24, 38, 20, 7)
    for y in range(29, 45):
        for x in range(5, 43):
            d = ((x - 24.0) / 19.0) ** 2 + ((y - 37.0) / 7.8) ** 2
            if d <= 1.0:
                c = rc("earth", 3 if (x + y) % 3 == 0 else 1)
                if d < 0.45:
                    c = rc("ink", 0)
                elif d < 0.62:
                    c = rc("soil", 1)
                base.px(x, y, c)
    # Timber shoring planks around pit rim
    base.hline(14, 33, 31, rc("wood", 4))
    base.hline(15, 32, 41, rc("wood", 2))
    # Expedition shovel leaning at bottom-right (x=37..42, y=32..42)
    base.line(39, 31, 42, 40, rc("cedar", 5))
    base.rect(41, 40, 43, 42, rc("steel", 4))

    # Heavy 3-legged timber tripod converging at apex pulley (cx=24, cy=6)
    legs = [((7, 42), (23, 6)), ((40, 42), (25, 6)), ((24, 29), (24, 7))]
    for (x0, y0), (x1, y1) in legs:
        base.line(x0 - 1, y0, x1 - 1, y1, rc("wood", 0))
        base.line(x0, y0, x1, y1, rc("cedar", 5))
        base.line(x0 + 1, y0, x1 + 1, y1, rc("wood", 2))
    # Iron apex shackle & pulley block (x=21..27, y=4..10)
    base.rect(21, 5, 27, 9, rc("steel", 4))
    base.hline(22, 26, 5, rc("steel", 6))
    base.frame(21, 4, 27, 10, rc("steel", 0))
    # Static upper hoist chain from pulley to y=16
    for cy_ch in range(10, 17):
        base.px(24, cy_ch, rc("steel", 5 if cy_ch % 2 == 0 else 2))

    # Hand-crank winch drum on left tripod leg (x=9..15, y=25..31, cell 0,1 static!)
    base.rect(10, 26, 14, 30, rc("straw", 4))
    base.frame(9, 25, 15, 31, rc("steel", 1))

    # Animate hoisted golden clockwork bell-relic in (1,1) & (1,2) ONLY (x=16..31, y=16..47)!
    frames: list[Canvas] = []
    lifts = (0, -1, -1, -2, -1, -1, 0, 0)
    for fi in range(nf):
        cv = base.clone()
        ry_top = 20 + lifts[fi]

        # Hoist chain in cell (1,1) from y=16..ry_top
        for cy_ch in range(16, ry_top + 1):
            cv.px(24, cy_ch, rc("steel", 5 if (cy_ch + fi) % 2 == 0 else 2))

        # Ancient golden clockwork bell-vessel relic (x=18..29, y = ry_top .. ry_top+14)
        for dy in range(14):
            y = ry_top + dy
            rx = 3 if dy < 3 else (4 if dy < 9 else 5)
            for dx in range(-rx, rx + 1):
                x = 24 + dx
                if abs(dx) == rx or dy == 0 or dy == 13:
                    c = rc("cha", 1)
                elif dy in (4, 9):
                    # Ancient verdigris clockwork rune band!
                    c = rc("teal", 5 if (dx + fi) % 3 == 0 else 3)
                elif dx < -1:
                    c = rc("yellow", 5)
                elif dx <= 1:
                    c = rc("yellow", 4)
                else:
                    c = rc("orange", 2)
                cv.px(x, y, c)

        # Relic sparkle & falling golden dust mote inside (1,1)/(1,2)
        if fi in (2, 3):
            draw_sparkle(cv, 21, ry_top + 3, 2 if fi == 3 else 1)
        cv.px(20 + (fi % 7), 36 + (fi % 4), rc("straw", 5))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-relic-excavation-crane", frames, {(1, 1), (1, 2)})
    return frames


def build_curse_ward_capsule() -> list[Canvas]:
    """15. `bd-v7-kit-curse-ward-capsule` (`2x3` = `32x48`px, `12f`)."""
    w, h, nf = 32, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 16, 43, 12, 4)
    # Heavy octagonal stone & brass expedition pedestal (x=5..26, y=31..45)
    fill_ashlar(base, 5, 32, 26, 44, ramp="ibushi", base=3, course_h=4, block_w=6)
    fill_stone_top(base, 4, 30, 27, 33, ramp="stone", base=5, slab_w=6, slab_h=3)
    base.hline(4, 27, 45, rc("ibushi", 0))

    # Brass pressure-gauge dial on pedestal front (cx=16, cy=38, r=4.2)
    base.disc(16, 38, 4.5, rc("cha", 1))
    base.disc(16, 38, 3.6, rc("yellow", 4))
    base.disc(16, 38, 2.6, rc("cream", 6))

    # Armored glass chamber frame & domed brass finial cap (x=8..23, y=4..30)
    # Domed brass-and-iron top cap (y=4..10)
    base.ellipse(15.5, 9, 7.5, 3.5, rc("yellow", 4))
    base.ellipse(15.0, 8, 5.0, 2.5, rc("yellow", 5))
    base.rect(14, 3, 17, 6, rc("steel", 5))
    contour_opaque(base, 7, 2, 24, 11, rc("cha", 0))

    # Vertical brass tie-rods flanking glass tube (x=8 and x=23, y=10..30)
    for tx in (8, 23):
        base.vline(tx, 10, 30, rc("yellow", 4 if tx == 8 else 3))
        base.vline(tx + (-1 if tx == 8 else 1), 10, 30, rc("cha", 0))
    # Dark glass chamber interior background (x=9..22, y=11..29)
    base.rect(9, 11, 22, 29, rc("glass", 1))
    base.vline(10, 11, 29, rc("glass", 4))
    base.hline(8, 23, 10, rc("cha", 1))
    base.hline(8, 23, 30, rc("yellow", 4))

    # Animate swirling abyssal miasma mist inside cylinder + sweeping gauge needle!
    frames: list[Canvas] = []
    needle_tips = [
        (14, 37), (15, 36), (16, 36), (17, 36), (18, 37), (18, 38),
        (18, 37), (17, 36), (16, 36), (15, 36), (14, 37), (14, 38),
    ]
    for fi in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * fi / nf

        # Swirling miasma & teal mana wisps inside glass tube (x=10..21, y=12..29)
        mist_top = 15 + int(round(2.5 * math.sin(phase)))
        for y in range(12, 30):
            for x in range(10, 22):
                wave = math.sin(phase + y * 0.35 + x * 0.25)
                if y >= mist_top:
                    if wave > 0.45:
                        cv.px(x, y, rc("pink", 4 if y < mist_top + 4 else 2))
                    elif wave > -0.15:
                        cv.px(x, y, rc("ink", 2))
                    else:
                        cv.px(x, y, rc("teal", 3) if (x + y + fi) % 7 == 0 else rc("ink", 0))
                elif (x + y + fi) % 9 == 0:
                    cv.px(x, y, rc("teal", 4))

        # Re-stamp crisp front glass specular highlight bar so glass feels solid & glossy!
        cv.vline(11, 12, 28, rc("coolwhite", 5))
        cv.vline(12, 13, 20, rc("glass", 6))

        # Gauge needle in lower pedestal (cx=16, cy=38)
        nx, ny = needle_tips[fi]
        cv.line(16, 38, nx, ny, rc("red", 4))
        cv.px(16, 38, rc("cha", 1))
        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-curse-ward-capsule",
        frames,
        {(0, 0), (1, 0), (0, 1), (1, 1), (0, 2), (1, 2)},
    )
    return frames


def build_ancient_automaton_torso() -> list[Canvas]:
    """16. `bd-v7-kit-ancient-automaton-torso` (`3x3` = `48x48`px, `12f`)."""
    w, h, nf = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 39, 21, 6.5)
    # Mossy rubble mound & broken temple flagstones at base (x=3..44, y=29..45)
    for y in range(30, 45):
        for x in range(4, 44):
            d = ((x - 24.0) / 20.0) ** 2 + ((y - 38.0) / 7.2) ** 2
            if d <= 1.0:
                hv = hash2d(x // 2, y // 2, 131) % 4
                base.px(x, y, rc("flagstone", 2 + hv))
    contour_opaque(base, 3, 29, 45, 45, rc("stone", 0))

    # Left intact colossal bronze-and-stone pauldron (x=6..17, y=18..35)
    pauldron_l = [(7, 25), (11, 17), (18, 18), (17, 34), (8, 33)]
    base.poly(pauldron_l, rc("cha", 4))
    base.line(8, 24, 12, 18, rc("straw", 5))
    contour_opaque(base, 6, 16, 19, 35, rc("cha", 0))

    # Shattered right shoulder exposing ancient iron ribs & brass cog (x=30..41, y=20..36)
    base.poly([(30, 19), (38, 21), (41, 31), (31, 35)], rc("ibushi", 2))
    base.disc(35, 27, 3.2, rc("yellow", 3))
    base.disc(35, 27, 1.5, rc("ink", 0))
    for ry_rib in (23, 26, 30):
        base.hline(31, 39, ry_rib, rc("steel", 4))
    contour_opaque(base, 29, 18, 42, 36, rc("kuro", 0))

    # Central tilted armored bronze-stone chestplate (x=15..32, y=17..37)
    fill_ashlar(base, 15, 17, 32, 36, ramp="cha", base=3, course_h=5, block_w=7)
    # Recessed vertical core-vent slot on sternum (x=22..25, y=22..30)
    base.rect(22, 22, 25, 30, rc("ink", 0))
    base.frame(21, 21, 26, 31, rc("cha", 1))

    # Archaic domed cyclopean colossus head (x=16..31, y=4..18 -> strictly inside (1,0)/(1,1)!)
    for y in range(4, 18):
        rx = 6.8 * math.sqrt(max(0.2, 1.0 - ((y - 12) / 9.0) ** 2)) if y < 12 else 7.0
        for x in range(int(23.5 - rx), int(23.5 + rx) + 1):
            dx = (x - 23.5) / max(1.0, rx)
            if abs(dx) > 0.84 or y == 4:
                c = rc("cha", 0)
            elif dx < -0.25:
                c = rc("straw", 4)
            elif dx < 0.35:
                c = rc("cha", 4)
            else:
                c = rc("cha", 2)
            base.px(x, y, c)
    # Crest ridge & dark recessed cyclops visor cavity (x=18..29, y=11..15)
    base.vline(23, 5, 10, rc("straw", 5))
    base.rect(18, 11, 29, 15, rc("ink", 0))
    base.hline(18, 29, 10, rc("straw", 5))
    base.hline(18, 29, 16, rc("cha", 2))

    # Creeping verdigris & moss across shoulders and base (keep outside animated eye/vent!)
    scatter_moss(base, 6, 18, 16, 42, density=5, seed=201, ramp="moss")
    scatter_moss(base, 31, 22, 42, 42, density=5, seed=202, ramp="midori")
    draw_foliage_cluster(base, 12, 36, 4, ramp="foliage", seed=203)

    # Animate ONLY (1,0) and (1,1) (x=16..31, y=0..31): cyclops eye & chest core intermittent red pulse!
    frames: list[Canvas] = []
    # 0..2 dormant ember, 3..4 charge, 5..8 fierce crimson flare, 9..10 fade, 11 dormant
    pulse = (0, 0, 1, 2, 3, 5, 5, 4, 3, 2, 1, 0)
    for fi in range(nf):
        cv = base.clone()
        lv = pulse[fi]
        if lv == 0:
            cv.px(23, 13, rc("maple", 2))
            cv.px(23, 25, rc("maple", 1))
        elif lv == 1:
            cv.rect(23, 12, 24, 13, rc("red", 2))
            cv.vline(23, 24, 27, rc("red", 1))
        elif lv == 2:
            cv.disc(23.5, 13, 1.5, rc("red", 4))
            cv.px(23, 13, rc("orange", 4))
            cv.rect(23, 23, 24, 28, rc("red", 3))
        else:
            cv.disc(23.5, 13, 2.1, rc("red", 4))
            cv.rect(23, 12, 24, 13, rc("yellow", 5 if lv == 5 else 4))
            cv.hline(20, 27, 13, rc("red", 4 if lv == 5 else 3))
            cv.hline(19, 28, 16, rc("aka", 4))  # Red reflection on lower visor rim
            # Chest sternum core vent glow (strictly y <= 30 -> inside cell 1,1!)
            cv.rect(22, 23, 25, 29, rc("red", 3))
            cv.vline(23, 24, 28, rc("orange", 5 if lv == 5 else 4))
            if lv == 5:
                draw_sparkle(cv, 23, 13, 2, core=rc("yellow", 5), arm=rc("red", 4))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-ancient-automaton-torso", frames, {(1, 0), (1, 1)})
    return frames


def build_hill_of_swords_memorial() -> list[Canvas]:
    """17. `bd-v7-kit-hill-of-swords-memorial` (`4x3` = `64x48`px, `12f`)."""
    w, h, nf = 64, 48, 12
    base = Canvas(w, h)

    # Windswept snowy-mossy memorial mound (x=2..61, y=22..45)
    draw_ground_shadow(base, 32, 39, 29, 7)
    for y in range(23, 46):
        ry_t = (y - 23) / 22.0
        rx = 14.0 + 15.5 * math.sin(min(1.0, ry_t * 1.15) * (math.pi / 2.0))
        for x in range(int(32.0 - rx), int(32.0 + rx) + 1):
            hv = hash2d(x // 2, y // 2, 307) % 7
            if y < 27 + abs(x - 32) // 5 and hv < 4:
                # Pale snow-and-petal drift crest
                c = rc("coolwhite", 5 if hv < 2 else 4)
            elif hv in (0, 1):
                c = rc("moss", 3 if x < 34 else 2)
            elif hv == 2:
                c = rc("pink", 4) if (x + y) % 5 == 0 else rc("pavement", 4)
            else:
                c = rc("pavement", 3 if x < 32 else 2)
            base.px(x, y, c)
    contour_opaque(base, 1, 22, 62, 46, rc("pavement", 0))

    # ~16 fallen warriors' swords planted across the mound at solemn angles
    minor_swords = [
        (9, 25, 36, 0), (14, 19, 32, -1), (19, 15, 28, 0), (23, 18, 30, 1),
        (12, 28, 41, 0), (20, 27, 40, -1), (26, 29, 42, 0),
        (38, 28, 42, 0), (41, 17, 29, 0), (45, 15, 28, 1), (50, 20, 33, 0),
        (55, 25, 37, -1), (44, 27, 40, 0), (52, 29, 42, 1),
    ]
    for sx, sy_top, sy_bot, tilt in minor_swords:
        # Blade
        bx_bot = sx + tilt
        base.line(sx, sy_top + 3, bx_bot, sy_bot, rc("steel", 5))
        base.line(sx + 1, sy_top + 3, bx_bot + 1, sy_bot, rc("ibushi", 2))
        # Crossguard & pommel
        base.hline(sx - 2, sx + 3, sy_top + 3, rc("yellow", 3 if sx % 2 == 0 else 4))
        base.vline(sx, sy_top, sy_top + 2, rc("wood", 2))
        base.px(sx, sy_top, rc("steel", 5))

    # Central colossal slab-greatsword monument (x=28..36, y=3..35)
    # Grip & pommel (y=3..11)
    base.rect(31, 4, 33, 11, rc("darkwood", 3))
    base.vline(31, 4, 11, rc("cha", 4))
    base.disc(32, 3, 1.8, rc("steel", 5))
    # Heavy battered iron crossguard (x=25..39, y=12..14)
    base.rect(25, 12, 39, 14, rc("ibushi", 4))
    base.hline(26, 38, 12, rc("steel", 6))
    base.frame(25, 11, 39, 14, rc("kuro", 0))
    # Broad notched colossal iron slab blade (x=29..35, y=15..34)
    for y in range(15, 35):
        for x in range(29, 36):
            if x in (29, 35):
                c = rc("steel", 6 if x == 29 else 4)
            elif x == 32:
                c = rc("kuro", 1)  # Central fuller groove
            elif x < 32:
                c = rc("steel", 4)
            else:
                c = rc("ibushi", 2)
            # Battle notch on right edge
            if y == 23 and x == 35:
                c = rc("kuro", 0)
            base.px(x, y, c)
    base.vline(28, 15, 33, rc("kuro", 0))
    base.vline(36, 15, 33, rc("kuro", 0))
    # Snow mounded at greatsword entry into turf
    base.hline(28, 36, 34, rc("coolwhite", 5))

    # Animate crimson hilt cloth ribbon + drifting snow/blossom wind across the sky & hill!
    frames: list[Canvas] = []
    mote_seeds = [
        (6, 8, True), (18, 6, False), (29, 18, True), (44, 9, False),
        (54, 14, True), (14, 24, False), (38, 22, True), (50, 26, False),
    ]
    for fi in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * fi / nf

        # Fluttering tattered crimson cape/cloth strip tied to greatsword hilt (x=33..45, y=9..18)
        for dx_c in range(1, 11):
            ry = 10 + dx_c // 3 + int(round(math.sin(phase - dx_c * 0.55) * 1.4))
            rx = 33 + dx_c
            cv.px(rx, ry, rc("aka", 4 if dx_c < 7 else 5))
            cv.px(rx, ry + 1, rc("maple", 2))

        # Diagonal wind-blown snow & pale blossom petals looping seamlessly across 12 frames!
        for m_i, (mx0, my0, is_petal) in enumerate(mote_seeds):
            prog = ((fi / nf) + m_i * 0.125) % 1.0
            mx = int(round(mx0 + prog * 16)) % 58 + 3
            my = int(round(my0 + prog * 10 + math.sin(phase + m_i) * 1.0))
            if 2 <= my <= 42:
                c_m = rc("pink", 5) if is_petal else rc("white", 6)
                cv.px(mx, my, c_m)
                if not is_petal and mx - 1 >= 2:
                    cv.px(mx - 1, my, rc("coolwhite", 4))

        frames.append(cv)

    _assert_static_cells(
        "bd-v7-kit-hill-of-swords-memorial",
        frames,
        {(c_x, c_y) for c_y in range(3) for c_x in range(4)},
    )
    return frames


def build_iron_chain_bridge_ew() -> list[Canvas]:
    """18. `bd-v7-kit-iron-chain-bridge-ew` (`4x2` = `64x32`px, `1f`, `bridge: "ew"`).

    STRICT RULE:
      - `y=0` (`py=0..15`) = upper iron chain suspension railing (`upper`).
      - `y=1` (`py=16..31`) = 100% OPAQUE (`alpha=255` on every pixel `x=0..63, y=16..31`)
        riveted iron-plate & timber plank walkable deck (`lower`)!
    """
    w, h = 64, 32
    cv = Canvas(w, h)

    # 1) Walkable Deck Row y=1 (py = 16..31, x = 0..63) — 100% OPAQUE!
    for y in range(16, 32):
        for x in range(64):
            if y == 16:
                # Crisp top edge contour of northern steel curb girder
                c = rc("kuro", 0)
            elif y == 17:
                # Sunlit top bevel of northern curb girder
                c = rc("steel", 6 if (x % 8 != 0) else 4)
            elif y == 18:
                # Inner girder shadow lip dropping onto deck
                c = rc("ibushi", 2)
            elif 19 <= y <= 28:
                # Alternating iron tread-plate bays & reinforced dark timber planks (seamless EW!)
                bay = x % 16
                if bay in (0, 15):
                    # Transverse steel cross-tie strip with rivets
                    c = rc("steel", 5 if y in (20, 26) else 3)
                elif bay in (7, 8):
                    # Mid-span steel seam strip
                    c = rc("ibushi", 4 if (y % 3 == 0) else 2)
                else:
                    # Heavy timber bridge planks with iron diamond-tread center runner (y=22..25)
                    if 22 <= y <= 25:
                        tread = (x + y) % 3 == 0
                        c = rc("steel", 5 if tread else 3)
                    else:
                        plank_seam = x % 4 == 0
                        c = rc("wood", 2 if plank_seam else (5 if y in (19, 26) else 4))
            elif y == 29:
                # Southern raised steel curb lip
                c = rc("steel", 6 if (x % 8 != 4) else 4)
            elif y == 30:
                # Southern outer girder face with rivets
                c = rc("ibushi", 4 if (x % 4 == 1) else 2)
            else:
                # y == 31: solid dark underside flange contour (alpha=255!)
                c = rc("kuro", 0 if (x % 8 != 3) else 1)
            cv.px(x, y, c)

    # 2) Upper Chain Railing Row y=0 (py = 0..15, x = 0..63) — transparent background above chasm!
    stanchions = (2, 20, 41, 59)
    for sx in stanchions:
        # Heavy riveted iron stanchion post (x = sx..sx+2, y = 3..15)
        cv.rect(sx, 4, sx + 2, 15, rc("ibushi", 3))
        cv.vline(sx, 4, 15, rc("steel", 5))
        cv.frame(sx - 1, 4, sx + 3, 15, rc("kuro", 0))
        # Brass-and-iron finial cap
        cv.rect(sx, 2, sx + 2, 3, rc("yellow", 4))
        cv.hline(sx, sx + 2, 1, rc("kuro", 0))

    # Heavy catenary iron chains sagging across spans + end-continuations at x=0..1 and x=62..63
    spans = [(-14, 2), (4, 20), (22, 41), (43, 59), (61, 77)]
    for x_a, x_b in spans:
        span_w = max(1.0, float(x_b - x_a))
        for x in range(max(0, x_a), min(64, x_b + 1)):
            t = (x - x_a) / span_w
            sag = 4.2 * (4.0 * t * (1.0 - t))
            cy_top = int(round(5.0 + sag))
            cy_low = min(14, cy_top + 4)
            # Upper main suspension chain (thick 2px links with bright metallic catchlight)
            link_hi = (x % 3) == 0
            cv.px(x, cy_top, rc("steel", 6 if link_hi else 4))
            cv.px(x, cy_top + 1, rc("kuro", 0))
            # Secondary safety chain
            cv.px(x, cy_low, rc("ibushi", 5 if ((x + 1) % 3 == 0) else 3))
            # Vertical hanger rod every 6px down to deck girder (y=15)
            if x % 6 == 3 and cy_top + 2 < 15:
                cv.vline(x, cy_top + 2, 15, rc("ibushi", 2))

    frames = [cv]
    _assert_opaque_cells("bd-v7-kit-iron-chain-bridge-ew", frames, [(0, 1), (1, 1), (2, 1), (3, 1)])
    return frames


def build_bone_arch_bridge_ns() -> list[Canvas]:
    """19. `bd-v7-kit-bone-arch-bridge-ns` (`3x4` = `48x64`px, `1f`, `bridge: "ns"`).

    STRICT RULE:
      - `x=1` (`px=16..31, y=0..63`) = 100% OPAQUE (`alpha=255` on every pixel)
        carved pale bone-stone walkway (`lower`, walkable NS)!
      - `x=0` (`px=0..15`) and `x=2` (`px=32..47`) = sculpted gothic bone-rib stone
        parapets & arch buttresses (`upper`)!
    """
    w, h = 48, 64
    cv = Canvas(w, h)

    # 1) Walkable Center Column x=1 (px = 16..31, y = 0..63) — 100% OPAQUE!
    for y in range(64):
        slab_row = y // 8
        slab_rem = y % 8
        for x in range(16, 32):
            if x in (16, 31):
                # Crisp curb joint against left/right ossuary parapets
                c = rc("stone", 1 if x == 31 else 2)
            elif x in (17, 30):
                # Sunlit inner stone border strip
                c = rc("cream", 5 if x == 17 else 3)
            elif 22 <= x <= 25:
                # Carved vertebral stone center runner (seamless NS!)
                seg = y % 4
                if seg == 0:
                    c = rc("stone", 2)
                elif seg == 1:
                    c = rc("cream", 6 if x < 25 else 5)
                else:
                    c = rc("cream", 4 if x in (23, 24) else 5)
            else:
                # Pale bone-limestone flagstones
                stagger = 4 if (slab_row % 2 == 1) else 0
                if slab_rem == 0:
                    c = rc("stone", 2)
                elif slab_rem == 1:
                    c = rc("cream", 5)
                else:
                    hv = hash2d(x + stagger, slab_row, 409) % 4
                    c = rc("cream", 4 if hv < 2 else 3)
            cv.px(x, y, c)

    # 2) Left (`x=0`, `px=0..15`) & Right (`x=2`, `px=32..47`) Bone-Rib Stone Parapets (`upper`)!
    for y in range(64):
        # Continuous inner parapet wall: px=8..15 on left, px=32..39 on right
        # Left parapet top surface (px=9..14) + contours (px=8, 15)
        cv.px(8, y, rc("stone", 0))
        cv.px(15, y, rc("stone", 0))
        for x in range(9, 15):
            joint = (y % 8) == 0
            cv.px(x, y, rc("stone", 2) if joint else rc("cream", 6 if x <= 11 else 4))

        # Right parapet top surface (px=33..38) + contours (px=32, 39)
        cv.px(32, y, rc("stone", 0))
        cv.px(39, y, rc("stone", 0))
        for x in range(33, 39):
            joint = (y % 8) == 0
            cv.px(x, y, rc("stone", 2) if joint else rc("cream", 5 if x <= 35 else 3))

        # Sculpted curved ancient rib-arch buttresses jutting outward on flanks!
        arch_phase = (y % 16) / 15.0
        rib_reach = int(round(5.0 * math.sin(arch_phase * math.pi)))  # 0..5px outward!
        if rib_reach > 0:
            # Left outer rib arch (extending to px = 8 - rib_reach)
            lx_out = 8 - rib_reach
            cv.hline(lx_out + 1, 7, y, rc("cream", 5 if (y % 16) < 8 else 3))
            cv.px(lx_out, y, rc("stone", 0))
            # Right outer rib arch (extending to px = 39 + rib_reach)
            rx_out = 39 + rib_reach
            cv.hline(40, rx_out - 1, y, rc("stone", 4 if (y % 16) < 8 else 2))
            cv.px(rx_out, y, rc("stone", 0))

    # Carved gothic bone-horn finials along both parapets at y = 6, 22, 38, 54
    for fy in (6, 22, 38, 54):
        # Left finial (px=6..15, fy-3..fy+3)
        cv.rect(7, fy - 2, 14, fy + 2, rc("cream", 5))
        cv.hline(8, 13, fy - 2, rc("white", 6))
        cv.frame(6, fy - 3, 15, fy + 3, rc("stone", 0))
        cv.px(10, fy, rc("kinari", 2))
        # Right finial (px=32..41, fy-3..fy+3)
        cv.rect(33, fy - 2, 40, fy + 2, rc("cream", 4))
        cv.hline(34, 39, fy - 2, rc("cream", 6))
        cv.frame(32, fy - 3, 41, fy + 3, rc("stone", 0))
        cv.px(37, fy, rc("kinari", 2))

    frames = [cv]
    _assert_opaque_cells("bd-v7-kit-bone-arch-bridge-ns", frames, [(1, 0), (1, 1), (1, 2), (1, 3)])
    return frames


def build_crimson_chalice_fountain() -> list[Canvas]:
    """20. `bd-v7-kit-crimson-chalice-fountain` (`3x3` = `48x48`px, `12f`)."""
    w, h, nf = 48, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 24, 38, 20, 7.5)
    # Grand octagonal dark obsidian-marble gothic courtyard basin (x=4..43, y=24..44)
    for y in range(25, 45):
        for x in range(4, 44):
            d_out = ((x - 23.5) / 19.5) ** 2 + ((y - 34.0) / 10.0) ** 2
            d_in = ((x - 23.5) / 15.8) ** 2 + ((y - 33.2) / 7.2) ** 2
            if d_out <= 1.0:
                if d_out > 0.88:
                    c = rc("kuro", 0)
                elif d_in >= 1.0:
                    # Molded black-marble rim with gilded gothic trim
                    if y > 38 and (x % 5 == 0):
                        c = rc("yellow", 4)
                    elif (x + y) < 52:
                        c = rc("ibushi", 5)
                    else:
                        c = rc("kuro", 2)
                else:
                    # Deep crimson pool inside basin!
                    c = rc("aka", 3) if d_in < 0.55 else rc("maple", 1)
                base.px(x, y, c)

    # Sculpted dark-marble & gold gothic chalice stem & upper goblet (x=16..31, y=6..31)
    _draw_shaded_cylinder(base, 23, 18, 31, 3, "kuro")
    base.hline(20, 26, 24, rc("yellow", 4))  # Gold knop ring on stem
    # Wide upper obsidian goblet bowl (x=16..31, y=7..18 -> strictly inside x=16..31!)
    for y in range(8, 19):
        rx = 7.2 * math.sqrt(max(0.2, 1.0 - ((y - 9) / 10.0) ** 2))
        for x in range(int(23.5 - rx), int(23.5 + rx) + 1):
            dx = (x - 23.5) / max(1.0, rx)
            if abs(dx) > 0.82 or y == 18:
                c = rc("kuro", 0)
            elif y == 9:
                c = rc("yellow", 5 if dx < 0 else 3)  # Gilded chalice lip
            elif dx < -0.2:
                c = rc("ibushi", 4)
            else:
                c = rc("kuro", 2)
            base.px(x, y, c)
    # Upper chalice crimson pool (x=18..29, y=7..10)
    base.ellipse(23.5, 8.5, 5.8, 1.8, rc("yellow", 4))
    base.ellipse(23.5, 8.5, 4.8, 1.2, rc("red", 4))

    # Animate ONLY center column (1,0), (1,1), (1,2) (x=16..31, y=0..47):
    # crimson fountain jet, 2 arched streams cascading into pool, and concentric ruby ripples!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        phase = 2.0 * math.pi * fi / nf

        # Central crimson fountain plume cresting in (1,0) (x=21..26, y=3..9)
        crest_h = 4 + int(round(1.0 * math.sin(phase)))
        for dy in range(crest_h):
            y = 8 - dy
            cv.px(23, y, rc("pink", 5) if dy == crest_h - 1 else rc("red", 4))
            cv.px(24, y, rc("red", 5 if dy < 2 else 3))
        cv.px(22, 6 + (fi % 2), rc("pink", 4))
        cv.px(25, 6 + ((fi + 1) % 2), rc("pink", 4))

        # Cascading crimson streams pouring over left & right goblet lips (x=17..19 and x=28..30, y=10..33)
        for sx_stream, offset in ((18, 0), (29, 3)):
            for y in range(10, 33):
                bead = (y - fi + offset) % 4
                c_s = rc("pink", 5) if bead == 0 else (rc("red", 4) if bead == 1 else rc("aka", 2))
                cv.px(sx_stream, y, c_s)
                if y > 18 and bead == 0:
                    cv.px(sx_stream + (1 if sx_stream == 18 else -1), y, rc("red", 3))

        # Concentric crimson-rose ripples in center pool (strictly clamped to x=16..31, y=31..39!)
        rip_r = 2.0 + ((fi % 6) / 6.0) * 5.0
        for sx_c in (19, 28):
            for ang_i in range(12):
                a = ang_i * (2.0 * math.pi / 12.0)
                rx_p = int(round(sx_c + math.cos(a) * rip_r))
                ry_p = int(round(33 + math.sin(a) * (rip_r * 0.45)))
                if 16 <= rx_p <= 31 and 30 <= ry_p <= 39:
                    cv.px(rx_p, ry_p, rc("pink", 4 if (fi % 6) < 3 else 3))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-crimson-chalice-fountain", frames, {(1, 0), (1, 1), (1, 2)})
    return frames


def build_inquisitor_brazier_pillar() -> list[Canvas]:
    """21. `bd-v7-kit-inquisitor-brazier-pillar` (`1x3` = `16x48`px, `12f`)."""
    w, h, nf = 16, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 8, 44, 6.5, 2.8)
    # Stepped gothic dark-stone plinth in cell (0,2) (y=36..45 — 100% static!)
    fill_ashlar(base, 2, 39, 13, 45, ramp="ibushi", base=3, course_h=3, block_w=5)
    fill_stone_top(base, 3, 36, 12, 39, ramp="stone", base=5, slab_w=4, slab_h=3)

    # Fluted gothic stone shaft (x=5..10, y=22..36)
    _draw_shaded_cylinder(base, 8, 22, 36, 3, "stone")
    base.hline(4, 11, 28, rc("kuro", 2))  # Iron collar ring
    base.hline(4, 11, 22, rc("stone", 6))

    # Spiked wrought-iron fire-basket capital in cell (0,1) (x=2..13, y=14..21)
    base.poly([(4, 21), (11, 21), (13, 15), (2, 15)], rc("kuro", 1))
    # Glowing coal bed visible between iron cage bars
    base.rect(4, 16, 11, 19, rc("red", 3))
    base.hline(5, 10, 17, rc("orange", 4))
    for bx in (3, 6, 9, 12):
        base.vline(bx, 13, 20, rc("kuro", 0 if bx > 7 else 2))
        base.px(bx, 12, rc("steel", 5))  # Gothic iron spike prong!
    base.hline(3, 12, 21, rc("kuro", 0))

    # Animate roaring orange brazier fire in (0,0) and (0,1) ONLY — bottom plinth (0,2) is 100% static!
    frames: list[Canvas] = []
    for fi in range(nf):
        cv = base.clone()
        draw_flame(cv, cx=8, base_y=16, width=8, height=11, frame_idx=fi, n_frames=nf, style="fire", seed=211)
        # Re-stamp front iron spike tips in front of flame base for authentic 3D cage depth!
        for bx in (4, 8, 11):
            cv.vline(bx, 14, 17, rc("kuro", 0))
            cv.px(bx, 13, rc("orange", 5 if (fi + bx) % 3 == 0 else 3))
        frames.append(cv)

    _assert_static_cells("bd-v7-kit-inquisitor-brazier-pillar", frames, {(0, 0), (0, 1)})
    return frames


def build_abyss_seeker_balloon() -> list[Canvas]:
    """22. `bd-v7-kit-abyss-seeker-balloon` (`2x3` = `32x48`px, `12f`)."""
    w, h, nf = 32, 48, 12
    base = Canvas(w, h)

    draw_ground_shadow(base, 16, 44, 11, 3.5)
    # Bottom cells (0,2) & (1,2) (y=32..47, 100% static!): stone & timber dispatch post + mail tubes
    fill_stone_top(base, 5, 39, 26, 45, ramp="stone", base=4, slab_w=6, slab_h=3)
    base.hline(5, 26, 45, rc("stone", 0))
    # Mooring bollard post at center (x=14..17, y=33..41)
    _draw_shaded_cylinder(base, 15, 33, 41, 2, "wood")
    base.hline(14, 17, 33, rc("yellow", 4))
    base.hline(14, 17, 35, rc("straw", 4))  # Rope knot on post (y=35)
    # Static vertical tether top stub at y=32..33 so bottom cells never change!
    base.vline(15, 32, 33, rc("straw", 4))

    # Brass dispatch mailbox & spare sealed record capsules at right (x=19..25, y=35..42)
    base.rect(20, 36, 24, 41, rc("cha", 4))
    base.hline(20, 24, 36, rc("yellow", 5))
    base.frame(19, 35, 25, 42, rc("cha", 0))
    # Two brass tube scrolls leaning at left (x=7..11, y=37..42)
    base.rect(8, 38, 9, 41, rc("yellow", 4))
    base.rect(10, 37, 11, 41, rc("yellow", 5))
    base.frame(7, 37, 12, 42, rc("cha", 0))

    # Animate buoyant seeker mail balloon & hanging record capsule in (0,0),(1,0),(0,1),(1,1) (y=0..31)!
    frames: list[Canvas] = []
    bobs = (0, 0, -1, -1, -2, -2, -1, -1, 0, 0, 1, 0)
    sways = (0, 1, 1, 1, 0, 0, -1, -1, -1, 0, 0, 0)
    for fi in range(nf):
        cv = base.clone()
        by = 13 + bobs[fi]
        bx = 15 + sways[fi]

        # Balloon envelope (rx=8.5, ry=8.5) with alternating parchment-cream & rust-red gore stripes!
        for y in range(by - 9, by + 9):
            ry_norm = (y - by) / 8.5
            if abs(ry_norm) > 1.0:
                continue
            # Teardrop taper toward throat at bottom
            taper = 1.0 if ry_norm < 0.3 else max(0.38, 1.0 - (ry_norm - 0.3) * 0.82)
            rx_row = 8.5 * math.sqrt(max(0.05, 1.0 - ry_norm * ry_norm * 0.75)) * taper
            for x in range(int(round(bx - rx_row - 1)), int(round(bx + rx_row + 1)) + 1):
                dx_norm = (x - bx) / max(1.0, rx_row)
                if abs(dx_norm) > 1.0:
                    continue
                if abs(dx_norm) > 0.84 or abs(ry_norm) > 0.90:
                    c = rc("cha", 0)
                else:
                    gore = int(math.floor((dx_norm + 1.0) * 2.5))
                    is_red = (gore % 2 == 1)
                    lit = 1 if (dx_norm < -0.15 and ry_norm < 0.25) else (-1 if dx_norm > 0.4 else 0)
                    c = rc("rooftile", 4 + lit) if is_red else rc("cream", 5 + lit)
                    # Cord netting diamond lines
                    if (x + y - bobs[fi]) % 5 == 0:
                        c = rc("cha", 2)
                cv.px(x, y, c)

        # Brass crown valve at top of balloon
        cv.hline(bx - 2, bx + 2, by - 9, rc("yellow", 5))

        # Warm mana-burner flame glowing inside envelope throat (y = by+8 .. by+10)
        burner_hi = (fi % 3 != 0)
        cv.rect(bx - 1, by + 8, bx + 1, by + 10, rc("yellow", 5) if burner_hi else rc("orange", 4))
        if burner_hi:
            cv.px(bx, by + 9, rc("white", 6))

        # Suspended sealed brass-and-leather record capsule (y = by+12 .. by+16)
        cap_y = by + 12
        cv.line(bx - 2, by + 9, bx - 1, cap_y, rc("straw", 3))
        cv.line(bx + 2, by + 9, bx + 1, cap_y, rc("straw", 3))
        cv.rect(bx - 2, cap_y, bx + 2, cap_y + 4, rc("cha", 4))
        cv.hline(bx - 2, bx + 2, cap_y + 1, rc("yellow", 5))
        cv.frame(bx - 3, cap_y, bx + 3, cap_y + 4, rc("cha", 0))

        # Mooring rope connecting capsule bottom down to y=31 (meets static post rope at y=32!)
        cv.line(bx, cap_y + 5, 15, 31, rc("straw", 4))

        frames.append(cv)

    _assert_static_cells("bd-v7-kit-abyss-seeker-balloon", frames, {(0, 0), (1, 0), (0, 1), (1, 1)})
    return frames


# ==============================================================================
# Kit Registry & Manifest Export (`tiledata/beodeul-ogv2-v7/kits/w07_manifest.json`)
# ==============================================================================


KIT_SPECS: list[dict] = [
    # --- Axis 4: Ecological Labyrinth & Monster-Camp Cooking (11 kits) ---
    {
        "kit_id": "bd-v7-kit-dungeon-wok-cauldron",
        "ko_name": "버들항 v7 · 미궁 대형 무쇠 가마솥 조리 화덕 3×2",
        "short_label": "미궁 무쇠가마솥 화덕",
        "axis": "axis4",
        "width": 3,
        "height": 2,
        "frames": 12,
        "builder": build_dungeon_wok_cauldron,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁야영", "가마솥", "화덕", "조리대", "전골"],
        "themes": ["dungeon", "cave", "던전", "동굴"],
        "description": "장작불 화덕 위 거대 무쇠 가마솥에서 붉은 전골 국물과 더운 김이 보글거리는 미궁 야영 조리대.",
    },
    {
        "kit_id": "bd-v7-kit-monster-feast-picnic",
        "ko_name": "버들항 v7 · 미궁 특식 만찬 돗자리 상차림 3×2",
        "short_label": "미궁 특식만찬 상차림",
        "axis": "axis4",
        "width": 3,
        "height": 2,
        "frames": 8,
        "builder": build_monster_feast_picnic,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁야영", "만찬", "돗자리", "특식", "수프"],
        "themes": ["dungeon", "cave", "던전", "동굴"],
        "description": "구운 거대 전갈 꼬리와 버섯 꼬치, 김이 모락모락 피어오르는 황금 수프 그릇이 차려진 야영 식탁.",
    },
    {
        "kit_id": "bd-v7-kit-living-armor-alcove",
        "ko_name": "버들항 v7 · 움직이는 갑옷 군락 벽감 3×2",
        "short_label": "움직이는 갑옷 벽감",
        "axis": "axis4",
        "width": 3,
        "height": 2,
        "frames": 8,
        "builder": build_living_armor_alcove,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁생태", "갑옷", "벽감", "연체생물"],
        "themes": ["dungeon", "ruin", "던전", "유적"],
        "description": "석조 벽감에 도열한 고대 중갑옷 3기의 투구 틈과 칼집 속에서 연체 생물 촉수가 미세하게 꿈틀대는 군락.",
    },
    {
        "kit_id": "bd-v7-kit-treasure-bug-coffer",
        "ko_name": "버들항 v7 · 보물벌레 의태 금화 상자 2×2",
        "short_label": "보물벌레 금화상자",
        "axis": "axis4",
        "width": 2,
        "height": 2,
        "frames": 12,
        "builder": build_treasure_bug_coffer,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁생태", "보물상자", "보물벌레", "금화"],
        "themes": ["dungeon", "ruin", "던전", "유적"],
        "description": "열린 참나무 보물상자 속 금화와 보석으로 위장한 딱정벌레 다리가 반짝이며 움직이는 의태 상자.",
    },
    {
        "kit_id": "bd-v7-kit-walking-mushroom-patch",
        "ko_name": "버들항 v7 · 걸어다니는 거대 버섯 군락 2×2",
        "short_label": "걷는 거대버섯 군락",
        "axis": "axis4",
        "width": 2,
        "height": 2,
        "frames": 8,
        "builder": build_walking_mushroom_patch,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁생태", "버섯", "포자", "군락"],
        "themes": ["dungeon", "cave", "forest", "던전", "동굴", "숲"],
        "description": "축축한 이끼 토양 위에서 통통한 붉은·황금 갓버섯들이 포자를 날리며 제자리에서 들썩이는 생태 지대.",
    },
    {
        "kit_id": "bd-v7-kit-carnivore-pitcher-bloom",
        "ko_name": "버들항 v7 · 거대 식충 벌레잡이 꽃 3×3",
        "short_label": "거대 식충 벌레잡이꽃",
        "axis": "axis4",
        "width": 3,
        "height": 3,
        "frames": 8,
        "builder": build_carnivore_pitcher_bloom,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁생태", "식충식물", "벌레잡이꽃", "덩굴"],
        "themes": ["dungeon", "forest", "던전", "숲"],
        "description": "달콤한 황금 꿀방울 김을 피워 올리며 포충낭 덮개 잎을 여닫는 대형 미궁 식충 식물.",
    },
    {
        "kit_id": "bd-v7-kit-labyrinth-revival-shrine",
        "ko_name": "버들항 v7 · 미궁 영혼 귀환 부활 제단 3×3",
        "short_label": "미궁 영혼부활 제단",
        "axis": "axis4",
        "width": 3,
        "height": 3,
        "frames": 12,
        "builder": build_labyrinth_revival_shrine,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁성소", "부활제단", "천사상", "마법불꽃"],
        "themes": ["dungeon", "ruin", "던전", "유적"],
        "description": "날개 펼친 수호 천사 석상이 받든 화반에서 생명의 백청색 마법 불꽃이 타오르는 미궁 성소.",
    },
    {
        "kit_id": "bd-v7-kit-golem-vegetable-garden",
        "ko_name": "버들항 v7 · 골렘 등껍질 지하 텃밭 3×2",
        "short_label": "골렘 등껍질 텃밭",
        "axis": "axis4",
        "width": 3,
        "height": 2,
        "frames": 8,
        "builder": build_golem_vegetable_garden,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁생태", "골렘", "지하텃밭", "채소"],
        "themes": ["dungeon", "cave", "던전", "동굴"],
        "description": "잠든 바위 골렘의 평평한 등 위 기름진 흙 이랑에서 싱싱한 양배추와 당근이 자라는 지하 텃밭.",
    },
    {
        "kit_id": "bd-v7-kit-slime-drying-rack",
        "ko_name": "버들항 v7 · 반투명 젤라틴 건조대 2×2",
        "short_label": "젤라틴 건조대",
        "axis": "axis4",
        "width": 2,
        "height": 2,
        "frames": 8,
        "builder": build_slime_drying_rack,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁야영", "건조대", "젤라틴", "약재"],
        "themes": ["dungeon", "cave", "던전", "동굴"],
        "description": "야영 나무 틀에 널어 말리는 분홍·하늘빛 반투명 슬라임 면발과 약초 다발이 산들거리는 건조대.",
    },
    {
        "kit_id": "bd-v7-kit-underground-ferry-dock",
        "ko_name": "버들항 v7 · 지하 호수 나룻배 계류장 3×2",
        "short_label": "지하호수 나룻배계류장",
        "axis": "axis4",
        "width": 3,
        "height": 2,
        "frames": 8,
        "builder": build_underground_ferry_dock,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "지하호수", "계류장", "나룻배", "선착장"],
        "themes": ["dungeon", "cave", "던전", "동굴"],
        "description": "이끼 낀 석조 계단 선착장 옆 어두운 지하 호수 물결 위에 등불 달린 작은 목선이 흔들리는 계류장.",
    },
    {
        "kit_id": "bd-v7-kit-mandrake-pot-crate",
        "ko_name": "버들항 v7 · 비명 뿌리약초 화분 상자 2×2",
        "short_label": "뿌리약초 화분상자",
        "axis": "axis4",
        "width": 2,
        "height": 2,
        "frames": 8,
        "builder": build_mandrake_pot_crate,
        "passable_cells": [],
        "star_cells": [],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "미궁약초", "뿌리약초", "귀마개", "화분상자"],
        "themes": ["dungeon", "forest", "던전", "숲"],
        "description": "두꺼운 보호 귀마개가 걸린 나무 상자 속 토기 화분에서 묶인 뿌리약초 잎사귀가 파르르 떨리는 채집 상자.",
    },
    # --- Axis 6: Vertical Great-Chasm Expedition & Dark Gothic Citadel (11 kits) ---
    {
        "kit_id": "bd-v7-kit-chasm-gondola-winch",
        "ko_name": "버들항 v7 · 수직 대공동 절벽 승강 곤돌라 3×4",
        "short_label": "절벽 승강 곤돌라",
        "axis": "axis6",
        "width": 3,
        "height": 4,
        "frames": 12,
        "builder": build_chasm_gondola_winch,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "대공동", "승강기", "곤돌라", "도르래"],
        "themes": ["cave", "mountain", "ruin", "동굴", "산", "유적"],
        "description": "거대 강철 톱니 도르래와 동력 증기통 아래 매달린 철제 케이지가 심연 수직 갱도에서 흔들리는 승강 설비.",
    },
    {
        "kit_id": "bd-v7-kit-abyss-luminescent-tree",
        "ko_name": "버들항 v7 · 심연 청록 발광 거목 3×4",
        "short_label": "심연 청록 발광거목",
        "axis": "axis6",
        "width": 3,
        "height": 4,
        "frames": 12,
        "builder": build_abyss_luminescent_tree,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "대공동", "발광거목", "태고림", "청록빛"],
        "themes": ["forest", "cave", "숲", "동굴"],
        "description": "거꾸로 자란 듯 휘어진 고목 가지 끝에서 청록빛 물방울이 떨어져 뿌리 웅덩이에 파문을 일으키는 태고림 거목.",
    },
    {
        "kit_id": "bd-v7-kit-relic-excavation-crane",
        "ko_name": "버들항 v7 · 특급 유물 발굴 삼각 크레인 3×3",
        "short_label": "유물 발굴 삼각크레인",
        "axis": "axis6",
        "width": 3,
        "height": 3,
        "frames": 8,
        "builder": build_relic_excavation_crane,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "탐굴대", "유물발굴", "삼각크레인", "고대유물"],
        "themes": ["mountain", "ruin", "cave", "산", "유적", "동굴"],
        "description": "깊은 탐굴 구덩이 속에서 청록 문양이 새겨진 황금 태엽 종 유물을 끌어올리는 통나무 삼각 크레인.",
    },
    {
        "kit_id": "bd-v7-kit-curse-ward-capsule",
        "ko_name": "버들항 v7 · 상승 부하 관측 수정 캡슐 2×3",
        "short_label": "부하 관측 수정캡슐",
        "axis": "axis6",
        "width": 2,
        "height": 3,
        "frames": 12,
        "builder": build_curse_ward_capsule,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "탐굴대", "관측기둥", "수정캡슐", "계기판"],
        "themes": ["cave", "ruin", "dungeon", "동굴", "유적", "던전"],
        "description": "장갑 수정 원통 속 심연 안개 농도가 일렁이고 하단 황동 압력계의 바늘이 움직이는 대공동 관측 기둥.",
    },
    {
        "kit_id": "bd-v7-kit-ancient-automaton-torso",
        "ko_name": "버들항 v7 · 반파된 태고 거신병 흉상 3×3",
        "short_label": "태고 거신병 흉상",
        "axis": "axis6",
        "width": 3,
        "height": 3,
        "frames": 12,
        "builder": build_ancient_automaton_torso,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "태고유적", "거신병", "기계유적", "외눈코어"],
        "themes": ["ruin", "dungeon", "mountain", "유적", "던전", "산"],
        "description": "이끼와 녹청이 낀 반파된 청동·석재 거신병의 외눈 코어와 흉부 동력로가 간헐적으로 붉게 점멸하는 유적.",
    },
    {
        "kit_id": "bd-v7-kit-hill-of-swords-memorial",
        "ko_name": "버들항 v7 · 무수한 대검의 추모 언덕 4×3",
        "short_label": "대검의 추모언덕",
        "axis": "axis6",
        "width": 4,
        "height": 3,
        "frames": 12,
        "builder": build_hill_of_swords_memorial,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0], [3, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "추모언덕", "대검", "검의언덕", "성채외곽"],
        "themes": ["field", "mountain", "ruin", "필드", "산", "유적"],
        "description": "눈바람과 꽃잎이 흩날리는 언덕 위에 거대 철판 대검과 주인 잃은 무수한 검들이 꽂혀 있는 비장한 추모비.",
    },
    {
        "kit_id": "bd-v7-kit-iron-chain-bridge-ew",
        "ko_name": "버들항 v7 · 심연 쇠사슬 철판 현수교(동서) 4×2",
        "short_label": "심연 쇠사슬현수교(가로)",
        "axis": "axis6",
        "width": 4,
        "height": 2,
        "frames": 1,
        "bridge": "ew",
        "builder": build_iron_chain_bridge_ew,
        "passable_cells": [[0, 1], [1, 1], [2, 1], [3, 1]],
        "star_cells": [],
        "lower_cells": [[0, 1], [1, 1], [2, 1], [3, 1]],
        "surface": "bridge",
        "tags": ["bridge", "다리", "현수교", "쇠사슬다리", "대공동"],
        "themes": ["cave", "mountain", "dungeon", "동굴", "산", "던전"],
        "description": "동서 방향 절벽과 수역을 잇는 심연 쇠사슬 철판 현수교. 윗줄은 사슬 난간(upper), 아랫줄은 100% 불투명 철판·널빤지 상판(lower 보행 가능).",
    },
    {
        "kit_id": "bd-v7-kit-bone-arch-bridge-ns",
        "ko_name": "버들항 v7 · 고대 백골 석조 아치교(남북) 3×4",
        "short_label": "백골 석조아치교(세로)",
        "axis": "axis6",
        "width": 3,
        "height": 4,
        "frames": 1,
        "bridge": "ns",
        "builder": build_bone_arch_bridge_ns,
        "passable_cells": [[1, 0], [1, 1], [1, 2], [1, 3]],
        "star_cells": [],
        "lower_cells": [[1, 0], [1, 1], [1, 2], [1, 3]],
        "surface": "bridge",
        "tags": ["bridge", "다리", "석조아치교", "백골다리", "고딕성채"],
        "themes": ["ruin", "dungeon", "cave", "유적", "던전", "동굴"],
        "description": "남북 방향 수역과 협곡을 건너는 고대 백골 석조 아치교. 중앙 열(x=1)은 100% 불투명 판석 상판(lower 보행 가능), 좌우 열은 갈비뼈 석조 난간(upper).",
    },
    {
        "kit_id": "bd-v7-kit-crimson-chalice-fountain",
        "ko_name": "버들항 v7 · 단죄 대성당 붉은 성배 분수 3×3",
        "short_label": "대성당 붉은성배분수",
        "axis": "axis6",
        "width": 3,
        "height": 3,
        "frames": 12,
        "builder": build_crimson_chalice_fountain,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0], [2, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "고딕성채", "대성당", "성배분수", "분수"],
        "themes": ["ruin", "dungeon", "유적", "던전"],
        "description": "검은 대리석과 황금 세공 성배 수반에서 진홍빛 물줄기가 솟구쳐 흘러내리는 고딕 성채 중정 분수.",
    },
    {
        "kit_id": "bd-v7-kit-inquisitor-brazier-pillar",
        "ko_name": "버들항 v7 · 단죄의 탑 쇠창살 화톳불 기둥 1×3",
        "short_label": "쇠창살 화톳불기둥",
        "axis": "axis6",
        "width": 1,
        "height": 3,
        "frames": 12,
        "builder": build_inquisitor_brazier_pillar,
        "passable_cells": [],
        "star_cells": [[0, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "고딕성채", "화톳불", "화대기둥", "조명"],
        "themes": ["ruin", "dungeon", "유적", "던전"],
        "description": "높은 고딕 석주 꼭대기 가시 쇠창살 바구니에서 맹렬한 주황 불길이 타오르는 성채 조명 기둥.",
    },
    {
        "kit_id": "bd-v7-kit-abyss-seeker-balloon",
        "ko_name": "버들항 v7 · 탐굴가 관측 열기구 우편통 2×3",
        "short_label": "관측 열기구 우편통",
        "axis": "axis6",
        "width": 2,
        "height": 3,
        "frames": 12,
        "builder": build_abyss_seeker_balloon,
        "passable_cells": [],
        "star_cells": [[0, 0], [1, 0]],
        "lower_cells": [],
        "surface": "land",
        "tags": ["prop", "탐굴대", "열기구", "관측우편통", "발송대"],
        "themes": ["mountain", "cave", "field", "산", "동굴", "필드"],
        "description": "황동 기록 캡슐을 매단 소형 줄무늬 마력 열기구가 계류 밧줄에 묶여 둥실거리는 탐굴가 발송대.",
    },
]


def build_all() -> None:
    """Build & verify all 22 W07 kits and write `tiledata/beodeul-ogv2-v7/kits/w07_manifest.json`."""
    manifest_entries: list[dict] = []
    for spec in KIT_SPECS:
        kit_id = spec["kit_id"]
        w_t = int(spec["width"])
        h_t = int(spec["height"])
        exp_frames = int(spec["frames"])
        frames = spec["builder"]()
        if len(frames) != exp_frames:
            raise AssertionError(f"{kit_id}: expected {exp_frames} frames, got {len(frames)}")

        save_v7_piece(kit_id, frames, w_t, h_t, bucket="kits")

        lower_set = {(int(c[0]), int(c[1])) for c in spec["lower_cells"]}
        upper_cells = [
            [cx, cy]
            for cy in range(h_t)
            for cx in range(w_t)
            if (cx, cy) not in lower_set
        ]

        entry: dict = {
            "kit_id": kit_id,
            "id": kit_id,
            "name": spec["short_label"],
            "ko_name": spec["ko_name"],
            "short_label": spec["short_label"],
            "axis": spec["axis"],
            "width": w_t,
            "height": h_t,
            "w": w_t,
            "h": h_t,
            "frames": exp_frames,
            "fps": 8,
            "passable_cells": spec["passable_cells"],
            "star_cells": spec["star_cells"],
            "lower_cells": spec["lower_cells"],
            "upper_cells": upper_cells,
            "surface": spec["surface"],
            "entrances": [],
            "tags": spec["tags"],
            "themes": spec["themes"],
            "description": spec["description"],
            "worker": "w07_labyrinth_abyss_kits.py",
        }
        if "bridge" in spec:
            entry["bridge"] = spec["bridge"]
        manifest_entries.append(entry)

    manifest_path = BATCH_DIR / "kits" / "w07_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(
            {
                "worker": "w07_labyrinth_abyss_kits.py",
                "bucket": "kits",
                "count": len(manifest_entries),
                "kits": manifest_entries,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"[w07-done] Verified {len(manifest_entries)}/22 kits -> {manifest_path}")


if __name__ == "__main__":
    build_all()
