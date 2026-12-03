#!/usr/bin/env python3
"""Worker W06 — Chapter 5B Labyrinth Trial & Sanctuary Throne (`beodeul-ogv2-v6`).

Produces 6 animated 16px-grid 3/4 top-down pixel-art kits strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0`):
1. `bd-v6-bld-ruined-king-tomb-entry` (`5x4` = `80x64`px, 12f, stairs at `(2,3)`)
2. `bd-v6-clone-mirror-chamber-core` (`3x3` = `48x48`px, 12f)
3. `bd-v6-golem-escape-bottle-altar` (`2x2` = `32x32`px, 12f)
4. `bd-v6-ancient-elf-flower-throne` (`3x3` = `48x48`px, 12f)
5. `bd-v6-labyrinth-gargoyle-statue` (`1x2` = `16x32`px, 12f)
6. `bd-v6-black-hole-spell-scorch` (`3x2` = `48x32`px, 12f)
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    KIT_FRAMES_DIR,
    PIECES_DIR,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    fill_ashlar,
    fill_stone_top,
    hash2d,
    rc,
    save_png_kit,
    scatter_moss,
)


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


# ==============================================================================
# 1. bd-v6-bld-ruined-king-tomb-entry (5x4 tiles = 80x64px, 12 frames)
#    Stair entrance at (2,3) = x=32..47, y=48..63; mana wisps in (2,2) ONLY.
# ==============================================================================


def _draw_mausoleum_gargoyle(cv: Canvas, side: str) -> None:
    """Sculpt crouching winged stone gargoyle perched on left (`x=8..22`) or right (`x=57..71`)."""
    is_left = side == "left"
    bx = 15 if is_left else 64
    c_con = rc("ibushi", 0)
    c_shd = rc("ibushi", 1)
    c_dark = rc("ibushi", 2)
    c_mid = rc("ibushi", 4 if is_left else 3)
    c_lit = rc("stone", 5 if is_left else 4)
    c_hi = rc("stone", 6 if is_left else 5)

    # Molded stone acroterion plinth directly beneath gargoyle claws (y=27..29)
    cv.rect(bx - 5, 27, bx + 5, 29, rc("stone", 4 if is_left else 3))
    cv.frame(bx - 5, 27, bx + 5, 29, c_con)
    cv.hline(bx - 4, bx + 4, 27, c_hi)

    # Dramatic bat-wings flaring outward & inner wing tip (x=5..22 left, x=57..74 right)
    if is_left:
        outer_w = [(4, 14), (12, 18), (12, 26), (7, 24), (4, 19)]
        inner_w = [(18, 18), (22, 15), (22, 21), (18, 25)]
    else:
        outer_w = [(75, 14), (67, 18), (67, 26), (72, 24), (75, 19)]
        inner_w = [(61, 18), (57, 15), (57, 21), (61, 25)]

    cv.poly(outer_w, c_dark)
    cv.poly(inner_w, c_dark)
    if is_left:
        cv.line(4, 14, 12, 18, c_hi)
        cv.line(4, 15, 4, 19, c_con)
        cv.line(4, 19, 11, 26, c_con)
        cv.line(7, 17, 7, 23, c_mid)
        cv.line(9, 18, 9, 24, c_shd)
        cv.px(4, 13, c_lit)
        cv.line(18, 18, 22, 15, c_lit)
        cv.line(22, 16, 22, 21, c_con)
        cv.line(22, 21, 18, 25, c_con)
    else:
        cv.line(75, 14, 67, 18, c_lit)
        cv.line(75, 15, 75, 19, c_con)
        cv.line(75, 19, 68, 26, c_con)
        cv.line(72, 17, 72, 23, c_mid)
        cv.line(70, 18, 70, 24, c_shd)
        cv.px(75, 13, c_mid)
        cv.line(61, 18, 57, 15, c_mid)
        cv.line(57, 16, 57, 21, c_con)
        cv.line(57, 21, 61, 25, c_con)

    # Crouched muscular torso & haunches with crisp dark stone silhouette (y=20..27)
    cv.rect(bx - 4, 21, bx + 4, 27, c_con)
    cv.rect(bx - 3, 21, bx + 3, 26, c_mid)
    cv.vline(bx - 3, 21, 26, c_lit)
    cv.vline(bx + 3, 21, 26, c_shd)
    cv.hline(bx - 1, bx + 1, 23, c_shd)
    cv.hline(bx - 1, bx + 1, 25, c_shd)

    # Sculpted horned gargoyle head (y=15..21)
    cv.rect(bx - 3, 16, bx + 3, 21, c_con)
    cv.rect(bx - 2, 17, bx + 2, 20, c_mid)
    cv.hline(bx - 2, bx + 1, 16, c_hi)
    # Curved stone horns
    cv.px(bx - 3, 14, c_hi)
    cv.px(bx - 2, 15, c_lit)
    cv.px(bx + 3, 14, c_lit)
    cv.px(bx + 2, 15, c_mid)
    # Recessed dark eye sockets & stone fangs
    cv.px(bx - 1, 18, c_con)
    cv.px(bx + 1, 18, c_con)
    cv.px(bx, 18, c_lit)
    cv.px(bx - 1, 20, c_hi)
    cv.px(bx + 1, 20, c_lit)

    # Clawed stone talons gripping the cornice lip (y=26..29)
    for tx in (bx - 3, bx - 2, bx + 2, bx + 3):
        cv.px(tx, 26, c_hi if tx < bx else c_lit)
        cv.px(tx, 27, c_mid)
        cv.px(tx, 28, c_con)


def build_ruined_king_tomb_entry() -> list[Canvas]:
    """5x4 (`80x64`px, 12f): Sunken classical royal tomb entrance with stair at `(2,3)`."""
    w, h, n_frames = 80, 64, 12
    base = Canvas(w, h)

    # 1. Grounded wing shadows & forecourt foundation
    draw_ground_shadow(base, 19.0, 59.0, 14.5, 3.2)
    draw_ground_shadow(base, 60.0, 59.0, 14.5, 3.2)
    draw_ground_shadow(base, 39.5, 61.2, 11.5, 2.0)

    # 2. Stepped 3/4 vaulted slate-stone mausoleum roof (y=4..27, x=7..72)
    for y in range(4, 28):
        t = (y - 4) / 23.0
        inset = int(round((1.0 - t) * 5.0))
        x0, x1 = 7 + inset, 72 - inset
        course = (y - 4) // 4
        ry = (y - 4) % 4
        stagger = 5 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                base.px(x, y, rc("ibushi", 0))
                continue
            bx = (x - x0 + stagger) // 10
            rx = (x - x0 + stagger) % 10
            bh = hash2d(bx, course, 601)
            ph = hash2d(x, y, 607)
            if ry == 3:
                idx = 1
            elif ry == 0:
                idx = 5 if x < 50 else 4
                if bh % 3 == 0:
                    idx += 1
            elif rx == 0:
                idx = 2
            else:
                idx = 3 + ((bh % 3) - 1)
                if x < 34 and (ph & 7) == 0:
                    idx += 1
                elif x > 54:
                    idx -= 1
            ramp = "stone" if (bh % 5 == 0 and ry < 3) else "ibushi"
            base.px(x, y, rc(ramp, max(1, min(6, idx))))

    # Chipped ruin notch in upper-right roof ridge + top ridge coping + finials
    base.clear_rect(60, 4, 64, 5)
    base.hline(12, 59, 4, rc("ibushi", 0))
    base.hline(13, 58, 5, rc("stone", 5))
    for rx in (16, 22, 28, 51, 57):
        base.px(rx, 3, rc("ibushi", 3))
        base.px(rx, 2, rc("ibushi", 1))
    # Broken royal obelisk crest at roof apex (x=37..42, y=1..7)
    base.rect(37, 4, 42, 7, rc("ibushi", 2))
    base.rect(38, 2, 41, 6, rc("stone", 4))
    base.vline(38, 2, 6, rc("stone", 6))
    base.px(39, 1, rc("stone", 5))
    base.px(40, 2, rc("ibushi", 1))
    base.vline(37, 4, 7, rc("ibushi", 0))
    base.vline(42, 4, 7, rc("ibushi", 0))

    # 3. Lower monumental ashlar mausoleum facade (x=8..71, y=28..58)
    fill_ashlar(base, 8, 28, 71, 58, ramp="ibushi", base=3, course_h=5, block_w=9, seed=613)
    fill_stone_top(base, 6, 27, 73, 29, ramp="stone", base=4, slab_w=8, slab_h=3, seed=617)
    base.hline(7, 72, 30, rc("ibushi", 0))
    for dx in range(9, 71, 3):
        base.px(dx, 30, rc("stone", 3))

    # Four fluted classical pilasters (outer: 9..14 & 65..70; inner: 22..27 & 52..57)
    for px0, px1, lit_bias in ((9, 14, 1), (22, 27, 1), (52, 57, 0), (65, 70, 0)):
        base.rect(px0, 31, px1, 57, rc("stone", 2 + lit_bias))
        base.vline(px0, 31, 57, rc("ibushi", 0))
        base.vline(px1, 31, 57, rc("ibushi", 0))
        base.vline(px0 + 1, 32, 56, rc("stone", 4 + lit_bias))
        base.vline(px0 + 3, 33, 55, rc("ibushi", 1))
        base.rect(px0 - 1, 31, px1 + 1, 33, rc("stone", 4 + lit_bias))
        base.hline(px0 - 1, px1 + 1, 33, rc("ibushi", 1))
        base.hline(px0, px1, 43, rc("stone", 4 + lit_bias))
        base.hline(px0, px1, 44, rc("ibushi", 1))
        base.rect(px0 - 1, 55, px1 + 1, 58, rc("stone", 3 + lit_bias))
        base.frame(px0 - 1, 55, px1 + 1, 58, rc("ibushi", 0))

    # Recessed gothic wall niches with weathered stone urn reliefs (x=16..20 & x=59..63)
    for nx0 in (16, 59):
        nx1 = nx0 + 4
        base.rect(nx0, 36, nx1, 50, rc("ibushi", 0))
        base.rect(nx0 + 1, 35, nx1 - 1, 36, rc("ibushi", 0))
        base.rect(nx0 + 1, 37, nx1 - 1, 49, rc("kuro", 1))
        base.rect(nx0 + 1, 44, nx1 - 1, 48, rc("stone", 3))
        base.px(nx0 + 2, 42, rc("stone", 4))
        base.hline(nx0 + 1, nx1 - 1, 43, rc("stone", 5))
        base.hline(nx0, nx1, 51, rc("stone", 4))

    # 4. Triangular classical pediment with carved Fallen King's Crown relief (x=20..59, y=9..27)
    for y in range(9, 28):
        half = int(round((y - 9) * 19.5 / 18.0))
        lx, rx = 39 - half, 40 + half
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                base.px(x, y, rc("ibushi", 0))
            elif x <= lx + 2:
                base.px(x, y, rc("stone", 6 if x == lx + 1 else 5))
            elif x >= rx - 2:
                base.px(x, y, rc("stone", 3 if x == rx - 1 else 4))
            elif y >= 26:
                base.px(x, y, rc("stone", 4 if y == 26 else 2))
            else:
                diag = (x + y) % 5
                base.px(x, y, rc("ibushi", 1 if diag == 0 else 2))

    # Ancient Fallen King's Crown relief inside tympanum (x=34..45, y=16..24)
    base.hline(35, 44, 24, rc("ibushi", 0))
    base.rect(35, 22, 44, 23, rc("cream", 3))
    base.hline(35, 43, 22, rc("yellow", 4))
    for sx, top_y in ((35, 18), (39, 16), (43, 18)):
        base.vline(sx, top_y, 21, rc("yellow", 4 if sx <= 39 else 3))
        base.vline(sx + 1, top_y + 1, 21, rc("cream", 3 if sx <= 39 else 2))
    base.px(40, 16, rc("ibushi", 1))
    base.px(37, 20, rc("yellow", 3))
    base.px(42, 20, rc("cream", 2))
    base.px(36, 23, rc("maple", 3))
    base.px(39, 23, rc("teal", 3))
    base.px(43, 23, rc("maple", 2))

    # Moss & creeping roof ivy BEFORE gargoyles so gargoyle silhouettes stay razor-crisp!
    scatter_moss(base, 11, 6, 68, 25, density=6, seed=653, ramp="moss")
    for vx, vy0, vlen in ((23, 13, 8), (25, 11, 7), (54, 12, 8), (56, 14, 7)):
        for dy in range(vlen):
            base.px(vx + ((dy // 2) % 2), vy0 + dy, rc("foliage", 4 if dy < 3 else 2))

    # 5. Twin crouching winged stone gargoyles on left (x=8..22) and right (x=57..71)
    _draw_mausoleum_gargoyle(base, "left")
    _draw_mausoleum_gargoyle(base, "right")

    # 6. Grand arched subterranean stair portal & wide sunken descending steps (x=28..51, y=29..62)
    acx, acy = 39.5, 44.0
    for y in range(29, 48):
        for x in range(28, 52):
            dx = (x - acx) / 11.5
            dy = (y - acy) / 14.5
            d = math.hypot(dx, dy)
            if 0.72 <= d <= 1.02:
                ang = int((math.atan2(y - acy, x - acx) + math.pi) * 5.0)
                if d >= 0.94 or d <= 0.77:
                    base.px(x, y, rc("ibushi", 0))
                else:
                    v_lit = 5 if x < 39 else 3
                    if ang % 2 == 0:
                        v_lit += 1
                    base.px(x, y, rc("stone", min(6, v_lit)))
            elif d < 0.72 and y >= 32:
                base.px(x, y, rc("ink", 0))

    # Carved keystone at arch crown (x=38..41, y=29..33)
    base.rect(38, 29, 41, 33, rc("stone", 5))
    base.frame(38, 29, 41, 33, rc("ibushi", 0))
    base.px(39, 30, rc("stone", 6))

    # Deep dark vault throat at y=33..45, x=32..47 (with receding inner side walls)
    base.rect(32, 34, 47, 46, rc("ink", 0))
    for y in range(35, 47):
        base.px(32, y, rc("ibushi", 0))
        base.px(33, y, rc("kuro", 1 if (y % 3) else 0))
        base.px(46, y, rc("kuro", 1 if ((y + 1) % 3) else 0))
        base.px(47, y, rc("ibushi", 0))

    # Tall stone cheek-walls flanking the sunken stair entrance (x=27..31 & x=48..52, y=45..62)
    for cx0, cx1, bias in ((27, 31, 1), (48, 52, 0)):
        fill_ashlar(base, cx0, 47, cx1, 61, ramp="stone", base=3 + bias, course_h=4, block_w=5, seed=631 + cx0)
        fill_stone_top(base, cx0, 45, cx1, 48, ramp="stone", base=4 + bias, slab_w=5, slab_h=3, seed=641 + cx0)

    # Wide descending sunken stone staircase in (2,3) & lower (2,2) (x=32..47, y=45..62)
    # Left cheek-wall casts diagonal shadow onto x=33..35 so stairs unmistakably sink BELOW ground!
    stair_steps = [
        (60, 62, "stone", 5, 3, 2),
        (57, 59, "stone", 4, 2, 3),
        (54, 56, "ibushi", 4, 2, 3),
        (51, 53, "ibushi", 3, 1, 4),
        (48, 50, "ibushi", 2, 0, 4),
        (45, 47, "kuro", 2, 0, 5),
    ]
    for sy0, sy1, sramp, tread_i, riser_i, shd_w in stair_steps:
        for y in range(sy0, sy1 + 1):
            for x in range(32, 48):
                if x == 32 or x == 47:
                    base.px(x, y, rc("ibushi", 0))
                    continue
                in_wall_shadow = x <= 32 + shd_w
                if y == sy0:
                    c_idx = max(1, tread_i - 2) if in_wall_shadow else tread_i
                    if x in (38, 43):
                        c_idx = max(1, c_idx - 1)
                    base.px(x, y, rc(sramp, c_idx))
                elif y == sy1:
                    base.px(x, y, rc(sramp, max(0, riser_i - (1 if in_wall_shadow else 0))))
                else:
                    base.px(x, y, rc(sramp, max(0, tread_i - (2 if in_wall_shadow else 1))))

    # 7. Lower mossy rubble & forest fern clusters flanking base (strictly outside (2,2)!)
    scatter_moss(base, 8, 49, 27, 58, density=4, seed=659, ramp="moss")
    scatter_moss(base, 52, 49, 71, 58, density=4, seed=661, ramp="moss")
    for fx, fy, fr in ((11, 57, 4), (23, 58, 3), (56, 58, 3), (68, 57, 4)):
        draw_foliage_cluster(base, fx, fy, fr, ramp="foliage", seed=670 + fx)
    for vx, vy0, vlen in ((16, 30, 7), (63, 30, 8)):
        for dy in range(vlen):
            base.px(vx + ((dy // 2) % 2), vy0 + dy, rc("foliage", 4 if dy < 3 else 2))

    # 8. 12-Frame Eerie Cyan-Violet Labyrinth Mana Wisps rising in cell (2,2) ONLY (x=32..47, y=32..47)
    frames: list[Canvas] = []
    wisp_tracks = [
        (36.0, 0.00, "cyan"),
        (40.0, 0.33, "violet"),
        (43.0, 0.67, "cyan"),
    ]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)
        aura_c = rc("teal", 2 if pulse > 0.55 else 1)
        for x in range(35, 45):
            if (x + f) % 2 == 0:
                cv.px(x, 45, aura_c)
                cv.px(x, 44, rc("ink", 2 if pulse > 0.4 else 1))

        for base_x, offset, kind in wisp_tracks:
            prog = ((f / n_frames) + offset) % 1.0
            head_y = 46.0 - prog * 12.0
            for seg in range(6):
                sy = int(round(head_y + seg * 1.1))
                if sy < 33 or sy > 46:
                    continue
                sway = math.sin(phase + seg * 0.85 + base_x) * 1.35
                sx = max(34, min(45, int(round(base_x + sway))))
                fade = 1.0 - max(0.0, (prog - 0.72) / 0.28)
                if fade <= 0.15:
                    continue
                if kind == "cyan":
                    if seg == 0 and fade > 0.65:
                        c = rc("glass", 6)
                    elif seg <= 2 and fade > 0.45:
                        c = rc("teal", 4)
                    else:
                        c = rc("glass", 3 if seg <= 3 else 2)
                else:
                    if seg == 0 and fade > 0.65:
                        c = rc("pink", 4)
                    elif seg <= 2 and fade > 0.45:
                        c = rc("pink", 3)
                    else:
                        c = rc("ink", 2)
                cv.px(sx, sy, c)
                if seg in (1, 2) and fade > 0.6 and 34 <= sx + 1 <= 45:
                    cv.px(sx + 1, sy, rc("teal", 2) if kind == "cyan" else rc("ink", 2))

        mx = 39 + int(round(math.cos(phase) * 3.0))
        my = 41 - (f % 6)
        cv.px(mx, my, rc("white", 6) if (f % 3 == 0) else rc("glass", 5))
        frames.append(cv)

    _assert_static_cells("bd-v6-bld-ruined-king-tomb-entry", frames, {(2, 2)})
    return frames


# ==============================================================================
# 2. bd-v6-clone-mirror-chamber-core (3x3 tiles = 48x48px, 12 frames)
#    Static shattered obsidian ring (y=32..46) + outer shards; center (1,0)/(1,1) pulses.
# ==============================================================================


def _draw_mirror_shard(
    cv: Canvas,
    cx: int,
    cy: int,
    tilt: int,
    tint: str = "violet",
) -> None:
    """Sculpt a suspended faceted black-and-silver mirror fragment (`7x9`px)."""
    pts = [
        (cx + tilt, cy - 4),
        (cx + 3, cy - 1),
        (cx + 2 - tilt, cy + 4),
        (cx - 3, cy + 1),
    ]
    cv.poly(pts, rc("kuro", 0))
    inner = [
        (cx + tilt, cy - 3),
        (cx + 2, cy - 1),
        (cx + 1 - tilt, cy + 3),
        (cx - 2, cy + 1),
    ]
    cv.poly(inner, rc("coolwhite", 3))
    cv.line(cx - 1, cy, cx + 1, cy - 2, rc("coolwhite", 5))
    cv.px(cx, cy - 2, rc("white", 6))
    glow = rc("pink", 4) if tint == "violet" else rc("yellow", 4)
    cv.px(cx, cy + 1, glow)
    cv.px(cx + (1 if tilt >= 0 else -1), cy, rc("glass", 4))
    cv.line(cx + tilt, cy - 4, cx - 3, cy + 1, rc("kuro", 4))
    cv.line(cx + 3, cy - 1, cx + 2 - tilt, cy + 4, rc("kuro", 0))


def build_clone_mirror_chamber_core() -> list[Canvas]:
    """3x3 (`48x48`px, 12f): Faceted obsidian-silver mirror boss core + 6 floating shards."""
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # 1. Shattered obsidian ritual floor ring (y=32..46, 100% static)
    draw_ground_shadow(base, 23.5, 40.5, 19.5, 5.5)
    for y in range(33, 46):
        for x in range(4, 44):
            dx = (x - 23.5) / 18.5
            dy = (y - 39.2) / 5.4
            d2 = dx * dx + dy * dy
            if d2 > 1.0:
                continue
            d = math.sqrt(d2)
            h_val = hash2d(x, y, 701)
            ang = math.atan2(y - 39.2, (x - 23.5) * 0.35)
            crack = abs(math.sin(ang * 4.0 + 0.4)) < 0.09
            if d >= 0.90:
                base.px(x, y, rc("kuro", 0 if y >= 39 else 2))
            elif 0.66 <= d <= 0.75:
                base.px(x, y, rc("ink", 0) if crack else rc("yellow", 3 if x < 24 else 2))
            elif d < 0.46:
                if d < 0.24:
                    base.px(x, y, rc("pink", 2) if (x + y) % 3 == 0 else rc("ink", 0))
                else:
                    base.px(x, y, rc("glass", 2 if y < 39 else 1))
            else:
                if crack:
                    base.px(x, y, rc("ink", 0))
                else:
                    lit = 4 if (x < 24 and y < 39) else (3 if y < 41 else 1)
                    if (h_val & 7) == 0:
                        lit += 1
                    base.px(x, y, rc("kuro", min(6, lit)))

    for x in range(8, 40):
        edge_y = int(round(39.2 + 5.4 * math.sqrt(max(0.0, 1.0 - ((x - 23.5) / 18.5) ** 2))))
        if 40 <= edge_y <= 45:
            base.px(x, edge_y, rc("kuro", 3 if x < 24 else 1))
            if edge_y + 1 < 47:
                base.px(x, edge_y + 1, rc("kuro", 0))

    fangs = [
        [(6, 38), (9, 32), (11, 39)],
        [(36, 39), (38, 32), (41, 38)],
        [(12, 43), (14, 38), (16, 44)],
        [(31, 44), (33, 38), (35, 43)],
    ]
    for pts in fangs:
        base.poly(pts, rc("kuro", 2))
        base.line(pts[0][0], pts[0][1], pts[1][0], pts[1][1], rc("coolwhite", 2))
        base.line(pts[1][0], pts[1][1], pts[2][0], pts[2][1], rc("kuro", 0))

    # 2. Four outer floating mirror shards in static left/right columns (x=0..15 & x=32..47)
    _draw_mirror_shard(base, 10, 12, 1, "violet")
    _draw_mirror_shard(base, 9, 24, -1, "gold")
    _draw_mirror_shard(base, 37, 12, -1, "gold")
    _draw_mirror_shard(base, 38, 24, 1, "violet")

    # 3. 12-Frame Animated Center Mirror Prism + 2 Inner Shards in (1,0) & (1,1) (x=16..31, y=0..31)
    frames: list[Canvas] = []
    bob_table = [0, 0, -1, -1, -1, 0, 0, 1, 1, 1, 0, 0]

    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        dy = bob_table[f]
        cy = 15 + dy

        # Two crisp inner floating mirror shards (matching scale & obsidian contour!) in x=16..31
        s1_y = 5 + (1 if f in (3, 4, 5, 6) else 0)
        s2_y = 27 - (1 if f in (2, 3, 4, 5) else 0)
        _draw_mirror_shard(cv, 19, s1_y, 0, "gold" if f % 2 == 0 else "violet")
        _draw_mirror_shard(cv, 28, s2_y, 0, "violet" if f % 2 == 0 else "gold")

        # Central Eerie Faceted Black-and-Silver Mirror Prism (x=18..29, cy-8..cy+12)
        # Upper obsidian-quicksilver pyramid cap (cy-8 .. cy-3)
        for r_i, py in enumerate(range(cy - 8, cy - 2)):
            hw = 1 + min(4, r_i)
            lx, rx = 23 - hw, 24 + hw
            for x in range(lx, rx + 1):
                if x == lx or x == rx:
                    cv.px(x, py, rc("kuro", 0))
                elif x <= 23:
                    cv.px(x, py, rc("coolwhite", 5 if x == lx + 1 else 3))
                else:
                    cv.px(x, py, rc("kuro", 3 if x == 24 else 1))
        cv.px(23, cy - 8, rc("kuro", 1))
        cv.px(23, cy - 7, rc("white", 6))

        # Main vertical faceted mirror chamber (x=18..29, cy-2 .. cy+4)
        cv.rect(18, cy - 2, 29, cy + 4, rc("kuro", 0))
        cv.vline(19, cy - 2, cy + 3, rc("coolwhite", 4))
        cv.vline(28, cy - 2, cy + 3, rc("kuro", 2))
        for py in range(cy - 2, cy + 4):
            for px in range(20, 28):
                diag = px + py - cy
                if diag <= 22:
                    c = rc("glass", 5)
                elif diag <= 25:
                    c = rc("coolwhite", 2)
                else:
                    c = rc("kuro", 2)
                cv.px(px, py, c)
        cv.hline(19, 28, cy + 4, rc("kuro", 0))

        # Pulsing Violet-and-Gold Replica Mana Silhouette inside the mirror pane
        pulse = 0.5 + 0.5 * math.sin(phase)
        split = 1 if f in (2, 3, 4, 8, 9, 10) else 0
        c_v_bright = rc("pink", 5 if pulse > 0.65 else 4)
        c_v_mid = rc("pink", 3 if pulse > 0.4 else 2)
        c_gold = rc("yellow", 5 if pulse > 0.5 else 4)
        cv.vline(23 - split, cy - 1, cy + 2, c_v_mid)
        cv.vline(24 + split, cy - 1, cy + 2, c_gold)
        cv.px(23, cy, rc("white", 6) if pulse > 0.55 else c_gold)
        cv.px(24, cy + 1, c_v_bright)
        cv.px(22, cy + 2, c_v_mid)
        cv.px(25, cy + 2, rc("yellow", 4))

        # Crisp 2px open levitation gap (cy+5..cy+6) bridged ONLY by thin central mana filament!
        cv.px(23, cy + 5, rc("pink", 4) if f % 2 == 0 else rc("yellow", 5))
        cv.px(24, cy + 6, rc("yellow", 4) if f % 2 == 0 else rc("pink", 3))

        # Detached hovering inverted lower obsidian-mirror spike (cy+7 .. cy+11)
        for r_i in range(5):
            py = cy + 7 + r_i
            hw = 4 - r_i
            lx, rx = 23 - hw, 24 + hw
            for x in range(lx, rx + 1):
                if x == lx or x == rx:
                    cv.px(x, py, rc("kuro", 0))
                elif x in (23, 24) and r_i < 3:
                    cv.px(x, py, rc("pink", 4) if x == 23 else rc("yellow", 4))
                elif x < 23:
                    cv.px(x, py, rc("coolwhite", 4 if r_i == 0 else 2))
                else:
                    cv.px(x, py, rc("kuro", 2))
        cv.hline(20, 27, cy + 7, rc("coolwhite", 4))
        cv.px(19, cy + 7, rc("kuro", 0))
        cv.px(28, cy + 7, rc("kuro", 0))

        # Orbiting violet/gold replica sparkles strictly inside x=16..31, y=1..31
        ox1 = max(17, min(30, int(round(23.5 + math.cos(phase) * 5.8))))
        oy1 = max(2, min(30, int(round(15.5 + math.sin(phase) * 8.5))))
        ox2 = max(17, min(30, int(round(23.5 - math.cos(phase) * 5.8))))
        oy2 = max(2, min(30, int(round(15.5 - math.sin(phase) * 8.5))))
        draw_sparkle(cv, ox1, oy1, 2 if f % 3 == 0 else 1, core=rc("white", 6), arm=rc("yellow", 4))
        draw_sparkle(cv, ox2, oy2, 2 if (f + 1) % 3 == 0 else 1, core=rc("pink", 5), arm=rc("pink", 3))

        frames.append(cv)

    _assert_static_cells("bd-v6-clone-mirror-chamber-core", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# 3. bd-v6-golem-escape-bottle-altar (2x2 tiles = 32x32px, 12 frames)
#    4 corked escape-golem flasks on left + broken flask & risen tiny golem on right.
# ==============================================================================


def _draw_corked_flask(cv: Canvas, x0: int, y0: int) -> None:
    """Draw a `5x8` corked glass alchemy flask (`x0..x0+4, y0..y0+7`) with static shell."""
    cv.hline(x0 + 1, x0 + 3, y0, rc("wood", 5))
    cv.hline(x0 + 1, x0 + 3, y0 + 1, rc("wood", 3))
    cv.px(x0 + 1, y0, rc("wood", 6))
    cv.hline(x0 + 1, x0 + 3, y0 + 2, rc("glass", 5))
    cv.px(x0, y0 + 2, rc("glass", 2))
    cv.px(x0 + 4, y0 + 2, rc("glass", 1))
    cv.rect(x0 + 1, y0 + 3, x0 + 3, y0 + 6, rc("glass", 3))
    cv.vline(x0, y0 + 3, y0 + 6, rc("glass", 1))
    cv.vline(x0 + 4, y0 + 3, y0 + 6, rc("glass", 0))
    cv.hline(x0 + 1, x0 + 3, y0 + 7, rc("glass", 0))
    cv.px(x0 + 1, y0 + 3, rc("white", 6))
    cv.px(x0 + 1, y0 + 4, rc("glass", 6))
    cv.px(x0 + 2, y0 + 6, rc("rooftile", 3))


def build_golem_escape_bottle_altar() -> list[Canvas]:
    """2x2 (`32x32`px, 12f): Dungeon shelf of 4 corked golem flasks + risen mini rescue golem."""
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & stone dungeon altar pedestal (y=20..30)
    draw_ground_shadow(base, 15.5, 29.0, 14.2, 2.2)
    fill_ashlar(base, 2, 23, 29, 29, ramp="stone", base=3, course_h=4, block_w=7, seed=801)
    fill_stone_top(base, 1, 20, 30, 23, ramp="stone", base=5, slab_w=7, slab_h=3, seed=809)
    scatter_moss(base, 3, 25, 28, 29, density=5, seed=811, ramp="moss")

    # 2. Left 2-tier dungeon stone bottle rack (x=2..15, y=3..21)
    base.rect(2, 4, 15, 20, rc("ibushi", 1))
    fill_ashlar(base, 3, 5, 14, 19, ramp="ibushi", base=2, course_h=4, block_w=6, seed=821, contour=False)
    base.vline(2, 4, 20, rc("ibushi", 0))
    base.vline(15, 4, 20, rc("ibushi", 0))
    base.vline(3, 4, 20, rc("stone", 4))
    fill_stone_top(base, 1, 3, 16, 5, ramp="stone", base=5, slab_w=6, slab_h=2, seed=823)
    base.hline(2, 15, 12, rc("stone", 5))
    base.hline(2, 15, 13, rc("ibushi", 0))

    flask_origins = [
        (4, 4),
        (9, 4),
        (4, 13),
        (9, 13),
    ]
    for fx, fy in flask_origins:
        _draw_corked_flask(base, fx, fy)

    # 3. Shattered 5th glass flask & popped cork on stone slab (x=16..20, y=18..22, static!)
    base.px(16, 21, rc("wood", 5))
    base.px(17, 21, rc("wood", 3))
    base.px(17, 19, rc("glass", 5))
    base.px(18, 19, rc("white", 6))
    base.px(18, 20, rc("glass", 4))
    base.px(19, 20, rc("glass", 6))
    base.px(16, 20, rc("glass", 3))
    base.px(20, 21, rc("glass", 5))
    base.hline(18, 19, 21, rc("teal", 3))

    # 4. Tiny Risen Terracotta-Stone Rescue Golem on right pedestal (x=19..30, y=7..21)
    base.hline(21, 28, 21, rc("stone", 2))
    # Stout stone-and-terracotta legs & boots (y=17..20 — inside (1,1), 100% static!)
    for lx in (21, 26):
        base.rect(lx, 17, lx + 2, 20, rc("rooftile", 2))
        base.vline(lx, 17, 20, rc("rooftile", 0))
        base.vline(lx + 1, 17, 19, rc("rooftile", 4))
        base.hline(lx, lx + 2, 20, rc("stone", 1))
    base.hline(23, 25, 17, rc("rooftile", 0))

    # Domed ancient terracotta golem head & integrated heavy stone shoulders (no neck pinch!)
    base.rect(21, 10, 28, 16, rc("rooftile", 3))
    base.vline(21, 10, 16, rc("rooftile", 0))
    base.vline(28, 10, 16, rc("rooftile", 0))
    base.hline(22, 27, 10, rc("stone", 5))  # heavy stone collar/shoulder yoke
    base.vline(22, 11, 15, rc("rooftile", 4))
    base.hline(22, 27, 16, rc("stone", 2))

    # Articulated hanging rescue-golem arms & stone gauntlets (y=11..16; y=16..17 static!)
    base.rect(19, 11, 20, 16, rc("rooftile", 4))
    base.hline(19, 20, 11, rc("stone", 5))
    base.hline(19, 20, 15, rc("stone", 4))
    base.px(19, 16, rc("rooftile", 2))
    base.vline(18, 11, 16, rc("rooftile", 0))

    base.rect(29, 11, 30, 16, rc("rooftile", 2))
    base.hline(29, 30, 11, rc("stone", 3))
    base.hline(29, 30, 15, rc("stone", 2))
    base.px(30, 16, rc("rooftile", 0))
    base.vline(31, 11, 15, rc("rooftile", 0))

    # Domed clay helmet-head nestled into shoulders (x=22..27, y=7..10)
    base.rect(22, 7, 27, 10, rc("rooftile", 3))
    base.hline(23, 26, 7, rc("rooftile", 5))
    base.px(23, 8, rc("rooftile", 6))
    base.vline(22, 8, 9, rc("rooftile", 0))
    base.vline(27, 8, 9, rc("rooftile", 0))
    base.hline(23, 26, 9, rc("ink", 0))

    # 5. 12-Frame Bottle Core Shimmer + Risen Golem Chest Rune Pulse (cell (1,1) stays 100% static!)
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        for idx, (fx, fy) in enumerate(flask_origins):
            w_val = 0.5 + 0.5 * math.sin(phase - idx * (math.pi * 0.5))
            cx, cy = fx + 2, fy + 4
            if idx % 2 == 0:
                c_core = rc("white", 6) if w_val > 0.82 else (rc("teal", 5) if w_val > 0.45 else rc("teal", 4))
                c_halo = rc("glass", 5 if w_val > 0.5 else 4)
            else:
                c_core = rc("white", 6) if w_val > 0.82 else (rc("yellow", 5) if w_val > 0.45 else rc("yellow", 4))
                c_halo = rc("glass", 5) if w_val > 0.6 else rc("teal", 3)
            cv.px(cx, cy, c_core)
            cv.px(cx, cy + 1, rc("teal", 4) if idx % 2 == 0 else rc("rooftile", 5))
            cv.px(cx + 1, cy, c_halo)

        # Risen golem chest rune & visor pulse (strictly y <= 15 so cell (1,1) never changes!)
        gp = 0.5 + 0.5 * math.sin(phase * 2.0 if f >= 6 else phase)
        if gp > 0.78:
            r_core, r_rim = rc("white", 6), rc("yellow", 5)
            eye_c = rc("yellow", 5)
        elif gp > 0.45:
            r_core, r_rim = rc("yellow", 5), rc("teal", 4)
            eye_c = rc("yellow", 4)
        else:
            r_core, r_rim = rc("teal", 4), rc("rooftile", 1)
            eye_c = rc("rooftile", 5)

        cv.px(24, 12, r_rim)
        cv.px(25, 12, r_core)
        cv.px(24, 13, r_core)
        cv.px(25, 13, r_rim)
        cv.px(24, 9, eye_c)
        cv.px(25, 9, eye_c if gp > 0.5 else rc("ink", 0))

        if f in (2, 3, 4, 8, 9, 10):
            my = 5 - ((f - 2) % 2)
            mx = 24 + (f % 2)
            cv.px(mx, my, rc("yellow", 5) if (f % 3 == 2) else rc("teal", 4))

        frames.append(cv)

    _assert_static_cells("bd-v6-golem-escape-bottle-altar", frames, {(0, 0), (0, 1), (1, 0)})
    return frames


# ==============================================================================
# 4. bd-v6-ancient-elf-flower-throne (3x3 tiles = 48x48px, 12 frames)
#    Rose-ivy trellis + grimoire stacks + white-gold throne; (1,1) butterflies ONLY.
# ==============================================================================


def _draw_grimoire_stack(
    cv: Canvas,
    x0: int,
    base_y: int,
    books: list[tuple[int, int, str, int]],
) -> None:
    """Sculpt a teetering stack of thick leather-bound grimoires (`(dx, w, ramp, h)`)."""
    cur_y = base_y
    for idx, (dx, bw, bramp, bh) in enumerate(books):
        bx0 = x0 + dx
        bx1 = bx0 + bw - 1
        by0 = cur_y - bh + 1
        cv.rect(bx0, by0, bx1, cur_y, rc(bramp, 2))
        cv.hline(bx0, bx1, by0, rc(bramp, 4))
        cv.hline(bx0, bx1, cur_y, rc(bramp, 0))
        cv.vline(bx0, by0, cur_y, rc(bramp, 0))
        cv.vline(bx1, by0, cur_y, rc(bramp, 0))
        if idx % 2 == 0:
            cv.hline(bx0 + 2, bx1 - 1, by0 + 1, rc("cream", 5))
            if bh >= 4:
                cv.hline(bx0 + 2, bx1 - 1, by0 + 2, rc("cream", 4))
            cv.px(bx0 + 1, by0 + 1, rc("yellow", 4))
        else:
            cv.hline(bx0 + 1, bx1 - 2, by0 + 1, rc("cream", 5))
            if bh >= 4:
                cv.hline(bx0 + 1, bx1 - 2, by0 + 2, rc("cream", 4))
            cv.px(bx1 - 1, by0 + 1, rc("yellow", 4))
        cur_y = by0 - 1


def _draw_rose_blossom(cv: Canvas, cx: int, cy: int, kind: str) -> None:
    """Draw a crisp 3x3 pixel rose or sacred starlight flower on foliage."""
    if kind == "red":
        c_hi, c_mid, c_shd = rc("red", 5), rc("red", 4), rc("red", 2)
    elif kind == "pink":
        c_hi, c_mid, c_shd = rc("pink", 5), rc("pink", 4), rc("pink", 2)
    else:
        c_hi, c_mid, c_shd = rc("white", 6), rc("white", 5), rc("yellow", 4)
    cv.px(cx, cy, c_shd if kind != "white" else rc("yellow", 4))
    cv.px(cx - 1, cy, c_hi)
    cv.px(cx, cy - 1, c_hi)
    cv.px(cx + 1, cy, c_mid)
    cv.px(cx, cy + 1, c_mid if kind == "white" else c_shd)


def build_ancient_elf_flower_throne() -> list[Canvas]:
    """3x3 (`48x48`px, 12f): Living-Myth floral sanctuary throne; `(1,1)` animates ONLY."""
    w, h, n_frames = 48, 48, 12
    base = Canvas(w, h)

    # 1. Sanctuary marble-and-moss dais (x=4..43, y=35..46, 100% static)
    draw_ground_shadow(base, 23.5, 43.0, 20.0, 3.6)
    for y in range(36, 45):
        for x in range(5, 43):
            dx = (x - 23.5) / 18.5
            dy = (y - 40.0) / 4.4
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            if d > 0.84:
                base.px(x, y, rc("white", 1 if y >= 41 else 3))
            elif 19 <= x <= 28 and y >= 36:
                if x in (19, 28):
                    base.px(x, y, rc("yellow", 4 if y < 42 else 3))
                else:
                    base.px(x, y, rc("red", 3 if y < 42 else 2))
            else:
                slab = ((x // 5) + (y // 3)) % 2
                base.px(x, y, rc("white", 5 if (slab == 0 and x < 26) else 4))

    for gx, gy in ((6, 42), (7, 43), (8, 43), (39, 43), (40, 42), (41, 43), (14, 44), (33, 44)):
        base.px(gx, gy, rc("lawn", 3 if (gx + gy) % 2 == 0 else 2))
    for px_x, px_y, pc in ((12, 43, rc("pink", 4)), (16, 42, rc("white", 6)), (31, 42, rc("red", 4)), (35, 43, rc("pink", 5))):
        base.px(px_x, px_y, pc)

    # 2. Deep Sanctuary Ivy Grotto Backdrop inside arch so white-gold throne & butterflies pop!
    for y in range(7, 35):
        half_w = int(round(math.sqrt(max(0.0, 1.0 - ((y - 23.0) / 17.5) ** 2)) * 14.5))
        for x in range(24 - half_w, 24 + half_w):
            h_leaf = hash2d(x, y, 911)
            if (x + y) % 4 == 0:
                base.px(x, y, rc("midori", 2 if (h_leaf & 3) == 0 else 1))
            else:
                base.px(x, y, rc("foliage", 1 if (h_leaf & 3) else 0))

    # Wrought white-and-gold garden trellis arch + lush rose-and-ivy canopy (static)
    for y in range(10, 37):
        for tx in (6, 9, 38, 41):
            base.px(tx, y, rc("white", 4 if tx < 24 else 3))
        if y % 3 == 0:
            base.hline(6, 9, y, rc("yellow", 3))
            base.hline(38, 41, y, rc("yellow", 3))
    for x in range(8, 40):
        ay = int(round(4.0 + ((x - 23.5) / 16.0) ** 2 * 8.0))
        base.px(x, ay, rc("yellow", 4))
        base.px(x, ay + 1, rc("white", 5))
        base.px(x, ay + 2, rc("white", 1))

    clusters = [
        (24, 5, 4), (17, 6, 4), (31, 6, 4),
        (11, 9, 4), (36, 9, 4),
        (8, 14, 4), (39, 14, 4),
        (7, 20, 4), (40, 20, 4),
        (8, 26, 3), (39, 26, 3),
    ]
    for cx, cy, cr in clusters:
        draw_foliage_cluster(base, cx, cy, cr, ramp="foliage", seed=900 + cx * 3 + cy)

    roses = [
        (23, 4, "white"), (19, 6, "pink"), (28, 6, "red"),
        (14, 8, "red"), (33, 8, "pink"), (10, 12, "white"), (37, 12, "red"),
        (7, 16, "pink"), (40, 16, "white"), (9, 21, "red"), (38, 21, "pink"),
        (7, 25, "white"), (40, 25, "red"),
    ]
    for rx, ry, rkind in roses:
        _draw_rose_blossom(base, rx, ry, rkind)

    # 3. Tall teetering stacks of ancient leather grimoires in outer columns (x=4..15 & x=32..43)
    _draw_grimoire_stack(
        base,
        4,
        41,
        [
            (0, 8, "cha", 4),
            (1, 7, "navy", 3),
            (0, 8, "rooftile", 4),
            (1, 7, "midori", 3),
            (0, 7, "maple", 3),
            (1, 6, "cha", 3),
        ],
    )
    _draw_grimoire_stack(
        base,
        10,
        42,
        [
            (0, 6, "wood", 4),
            (0, 6, "teal", 3),
            (1, 5, "rooftile", 3),
        ],
    )
    base.vline(7, 27, 30, rc("red", 4))

    _draw_grimoire_stack(
        base,
        36,
        41,
        [
            (0, 8, "wood", 4),
            (0, 7, "maple", 3),
            (1, 7, "navy", 4),
            (0, 7, "cha", 3),
            (1, 6, "midori", 3),
            (1, 6, "rooftile", 3),
        ],
    )
    _draw_grimoire_stack(
        base,
        32,
        42,
        [
            (0, 6, "cha", 4),
            (0, 6, "rooftile", 3),
            (0, 5, "navy", 3),
        ],
    )
    base.hline(32, 36, 31, rc("cream", 6))
    base.hline(32, 36, 32, rc("cream", 3))
    base.px(34, 31, rc("red", 4))

    # 4. Ornate Scalloped White-and-Gold Garden Throne (x=16..31, y=10..40)
    # Sculpted gothic-curved white marble & gold backrest with deep crimson-rose cameo upholstery!
    for y in range(11, 29):
        if y <= 13:
            hw = 3 + (y - 11)
        elif y <= 18:
            hw = 5  # flared ornate upper ears
        elif y <= 23:
            hw = 4  # graceful pinched waist
        else:
            hw = 5
        lx, rx = 23 - hw, 24 + hw
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                base.px(x, y, rc("yellow", 4 if x < 24 else 3))
            elif x == lx + 1 or x == rx - 1 or y <= 13:
                base.px(x, y, rc("white", 6 if x < 24 else 4))
            else:
                # Deep royal crimson-plum cameo cushion so golden butterflies contrast vividly!
                tuft = ((x + y) % 3 == 0)
                base.px(x, y, rc("maple", 3 if tuft else 2))

    # Crown finial & side scroll finials in (1,0) (y=10..15, static!)
    base.rect(22, 10, 25, 11, rc("yellow", 4))
    base.px(23, 9, rc("yellow", 5))
    base.px(24, 9, rc("white", 6))
    base.px(18, 14, rc("yellow", 5))
    base.px(29, 14, rc("yellow", 3))

    # Plush royal seat cushion (x=18..29, y=28..33) + white-and-gold scrolling armrests
    base.rect(18, 28, 29, 31, rc("red", 3))
    base.hline(19, 28, 28, rc("red", 4))
    base.hline(18, 29, 32, rc("yellow", 4))
    base.hline(18, 29, 33, rc("white", 2))
    for ax0, ax1, is_l in ((16, 18, True), (29, 31, False)):
        base.rect(ax0, 25, ax1, 33, rc("white", 5 if is_l else 3))
        base.hline(ax0, ax1, 25, rc("yellow", 4 if is_l else 3))
        base.vline(ax0 if is_l else ax1, 26, 33, rc("white", 0))
    for lx, lit_i in ((17, 5), (20, 4), (27, 3), (30, 3)):
        base.vline(lx, 34, 39, rc("white", lit_i))
        base.px(lx, 39, rc("yellow", 4 if lx < 24 else 3))
        base.px(lx, 40, rc("white", 1))

    # 5. 12-Frame Golden Mana Butterflies & Shimmering Petals in (1,1) ONLY (x=16..31, y=16..31)
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Butterfly 1: Radiant golden-white mana butterfly fluttering across dark ivy & cameo!
        bx1 = max(17, min(30, int(round(23.5 + math.cos(phase) * 5.2))))
        by1 = max(17, min(29, int(round(20.5 + math.sin(phase * 2.0) * 2.6))))
        if f % 2 == 0:
            cv.px(bx1, by1, rc("yellow", 3))
            cv.px(bx1 - 1, by1 - 1, rc("white", 6))
            cv.px(bx1 + 1, by1 - 1, rc("yellow", 5))
            cv.px(bx1 - 1, by1 + 1, rc("yellow", 4))
            cv.px(bx1 + 1, by1 + 1, rc("yellow", 4))
        else:
            cv.px(bx1, by1, rc("yellow", 3))
            cv.px(bx1, by1 - 1, rc("white", 6))
            cv.px(bx1 + 1, by1 - 1, rc("yellow", 5))

        # Butterfly 2: Golden-blush mana butterfly counter-orbiting lower in (1,1)
        bx2 = max(17, min(30, int(round(23.5 - math.cos(phase + 0.7) * 5.0))))
        by2 = max(18, min(29, int(round(25.0 - math.sin(phase) * 2.4))))
        if f % 2 == 1:
            cv.px(bx2, by2, rc("yellow", 3))
            cv.px(bx2 - 1, by2 - 1, rc("yellow", 5))
            cv.px(bx2 + 1, by2 - 1, rc("white", 6))
            cv.px(bx2 - 1, by2 + 1, rc("pink", 4))
            cv.px(bx2 + 1, by2 + 1, rc("yellow", 4))
        else:
            cv.px(bx2, by2, rc("yellow", 3))
            cv.px(bx2, by2 - 1, rc("yellow", 5))
            cv.px(bx2 - 1, by2 - 1, rc("pink", 5))

        # Drifting rose/white petals & golden mana dust strictly inside 16..31, 16..31
        px1 = 17 + ((f * 2) % 13)
        py1 = 17 + ((f + 3) % 13)
        cv.px(px1, py1, rc("white", 6) if f % 3 == 0 else rc("pink", 5))
        sx = 29 - (f % 11)
        sy = 18 + ((f * 3) % 11)
        cv.px(sx, sy, rc("yellow", 5))

        frames.append(cv)

    _assert_static_cells("bd-v6-ancient-elf-flower-throne", frames, {(1, 1)})
    return frames


# ==============================================================================
# 5. bd-v6-labyrinth-gargoyle-statue (1x2 tiles = 16x32px, 12 frames)
#    Static coursed dungeon plinth (y=18..30); gargoyle eyes flare in (0,0) ONLY.
# ==============================================================================


def build_labyrinth_gargoyle_statue() -> list[Canvas]:
    """1x2 (`16x32`px, 12f): Horned winged dungeon gargoyle statue; `(0,1)` 100% static."""
    w, h, n_frames = 16, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & coursed dungeon plinth (y=18..31, 100% static in (0,1))
    draw_ground_shadow(base, 7.5, 29.5, 6.8, 1.8)
    base.rect(1, 28, 14, 29, rc("ibushi", 2))
    base.hline(2, 13, 28, rc("stone", 3))
    base.frame(1, 28, 14, 29, rc("ibushi", 0))
    fill_ashlar(base, 2, 21, 13, 27, ramp="ibushi", base=3, course_h=3, block_w=5, seed=951)
    base.rect(5, 22, 10, 26, rc("ibushi", 1))
    base.vline(5, 22, 26, rc("ibushi", 0))
    base.hline(6, 9, 22, rc("ibushi", 0))
    base.px(7, 24, rc("stone", 3))
    base.px(8, 24, rc("ibushi", 2))
    scatter_moss(base, 3, 25, 12, 28, density=4, seed=953, ramp="moss")
    fill_stone_top(base, 1, 18, 14, 20, ramp="stone", base=5, slab_w=6, slab_h=2, seed=957)
    base.hline(2, 13, 21, rc("ibushi", 0))

    # 2. Crouched Horned Winged Stone Gargoyle (y=2..18, x=1..14)
    c_con = rc("ibushi", 0)
    base.poly([(1, 4), (5, 7), (5, 15), (2, 13), (1, 9)], rc("ibushi", 3))
    base.poly([(14, 4), (10, 7), (10, 15), (13, 13), (14, 9)], rc("ibushi", 2))
    base.px(1, 3, rc("stone", 5))
    base.line(1, 4, 4, 7, rc("stone", 5))
    base.vline(1, 5, 10, c_con)
    base.line(1, 10, 4, 15, c_con)
    base.vline(3, 7, 13, rc("ibushi", 1))

    base.px(14, 3, rc("ibushi", 4))
    base.line(14, 4, 11, 7, rc("ibushi", 4))
    base.vline(14, 5, 10, c_con)
    base.line(14, 10, 11, 15, c_con)
    base.vline(12, 7, 13, rc("ibushi", 1))

    # Hunched muscular stone torso, chest ribs & haunches (x=4..11, y=10..17)
    base.rect(4, 10, 11, 16, rc("ibushi", 3))
    base.vline(4, 10, 16, c_con)
    base.vline(11, 10, 16, c_con)
    base.vline(5, 10, 15, rc("stone", 5))
    base.px(6, 11, rc("stone", 4))
    base.hline(6, 9, 12, rc("ibushi", 1))
    base.hline(6, 9, 14, rc("ibushi", 1))
    base.vline(10, 11, 15, rc("ibushi", 2))

    # Clawed stone talons gripping plinth cornice at y=16..18 (static in (0,1)!)
    for tx in (4, 5, 10, 11):
        base.px(tx, 16, rc("stone", 4 if tx < 8 else 3))
        base.px(tx, 17, rc("ibushi", 3 if tx < 8 else 2))
        base.px(tx, 18, c_con)
    base.hline(6, 9, 17, c_con)

    # Backward-swept stone horns (y=2..5) & sculpted gargoyle head (x=5..10, y=4..10)
    base.px(4, 2, rc("stone", 5))
    base.px(5, 3, rc("stone", 6))
    base.px(4, 3, c_con)
    base.px(11, 2, rc("ibushi", 4))
    base.px(10, 3, rc("stone", 4))
    base.px(11, 3, c_con)

    base.rect(5, 4, 10, 10, c_con)
    base.rect(5, 5, 10, 9, rc("ibushi", 3))
    base.hline(6, 9, 4, rc("stone", 5))
    base.hline(5, 8, 5, rc("stone", 5))
    base.px(6, 5, rc("stone", 6))
    base.vline(4, 5, 8, c_con)
    base.vline(11, 5, 8, c_con)
    base.hline(6, 9, 8, rc("ibushi", 4))
    base.hline(6, 9, 9, rc("ibushi", 1))
    base.px(6, 9, rc("stone", 5))
    base.px(9, 9, rc("stone", 4))
    base.hline(5, 10, 6, rc("ibushi", 2))
    base.px(6, 7, c_con)
    base.px(9, 7, c_con)
    base.px(7, 7, rc("ibushi", 4))
    base.px(8, 7, rc("ibushi", 3))

    # 3. 12-Frame Ominous Crimson-Gold Intruder-Detection Eye Flare in (0,0) ONLY (y=0..15)
    frames: list[Canvas] = []
    flare_levels = [0, 1, 2, 3, 4, 5, 5, 4, 3, 2, 1, 0]

    for f in range(n_frames):
        cv = base.clone()
        lv = flare_levels[f]
        if lv == 1:
            cv.px(6, 7, rc("maple", 3))
            cv.px(9, 7, rc("maple", 3))
        elif lv == 2:
            cv.px(6, 7, rc("red", 3))
            cv.px(9, 7, rc("red", 3))
            cv.px(5, 7, rc("maple", 2))
            cv.px(10, 7, rc("maple", 2))
        elif lv == 3:
            cv.px(6, 7, rc("red", 4))
            cv.px(9, 7, rc("red", 4))
            cv.px(5, 7, rc("red", 3))
            cv.px(10, 7, rc("red", 3))
        elif lv == 4:
            cv.px(6, 7, rc("yellow", 5))
            cv.px(9, 7, rc("yellow", 5))
            cv.px(5, 7, rc("red", 4))
            cv.px(10, 7, rc("red", 4))
            cv.px(6, 8, rc("maple", 3))
            cv.px(9, 8, rc("maple", 3))
        elif lv == 5:
            # Razor-crisp crimson-gold eye blaze + horizontal slit glints (stone brow preserved!)
            cv.px(6, 7, rc("yellow", 5))
            cv.px(9, 7, rc("yellow", 5))
            cv.px(5, 7, rc("red", 4))
            cv.px(10, 7, rc("red", 4))
            cv.px(4, 7, rc("red", 3))
            cv.px(11, 7, rc("red", 3))
            cv.px(6, 8, rc("red", 4))
            cv.px(9, 8, rc("red", 4))
            cv.px(7, 7, rc("red", 3))
            cv.px(8, 7, rc("red", 3))

        frames.append(cv)

    _assert_static_cells("bd-v6-labyrinth-gargoyle-statue", frames, {(0, 0)})
    return frames


# ==============================================================================
# 6. bd-v6-black-hole-spell-scorch (3x2 tiles = 48x32px, 12 frames)
#    Semicircular gouged dungeon ashlar wall + imploding dark-gravity orb in (1,0)/(1,1).
# ==============================================================================


def build_black_hole_spell_scorch() -> list[Canvas]:
    """3x2 (`48x32`px, 12f): Gouged dungeon wall with collapsing gravity orb in `(1,0)/(1,1)`."""
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # 1. Grounded contact shadow & massive 3/4 dungeon ashlar wall (x=2..45, y=2..29)
    draw_ground_shadow(base, 23.5, 28.5, 21.5, 2.6)
    fill_ashlar(base, 3, 8, 44, 27, ramp="ibushi", base=3, course_h=5, block_w=8, seed=971)
    fill_stone_top(base, 3, 2, 44, 8, ramp="stone", base=5, slab_w=8, slab_h=3, seed=977)

    # Heavy left & right labyrinth buttress piers (x=3..9 & x=38..44, y=2..28, 100% static!)
    for px0, px1, bias in ((3, 9, 1), (38, 44, 0)):
        fill_ashlar(base, px0, 7, px1, 28, ramp="stone", base=3 + bias, course_h=4, block_w=6, seed=981 + px0)
        fill_stone_top(base, px0 - 1, 2, px1 + 1, 7, ramp="stone", base=5 + bias, slab_w=6, slab_h=3, seed=983 + px0)
    scatter_moss(base, 3, 20, 11, 28, density=5, seed=989, ramp="moss")
    scatter_moss(base, 36, 20, 44, 28, density=5, seed=991, ramp="moss")

    # 2. Smooth Semicircular Gravity-Gouged Crater biting cleanly through top wall coping!
    # Center at (23.5, 13.0) with radius 10.6 so x=14..33, y=2..25 is cleanly scooped out!
    gcx, gcy = 23.5, 13.0
    for y in range(2, 27):
        for x in range(13, 35):
            dist = math.hypot(x - gcx, (y - gcy) * 0.96)
            if dist < 8.0:
                if y <= 11:
                    # Upper bite cleanly annihilates the wall coping into open transparent air!
                    base.px(x, y, (0, 0, 0, 0))
                else:
                    # Deep concave interior shadow of the scooped lower wall thickness
                    base.px(x, y, rc("kuro", 0) if dist < 5.6 else rc("kuro", 1))
            elif dist <= 10.6:
                # 3D concave sheared masonry wall cross-section + scorched pale-silver fracture lip!
                if dist >= 9.7:
                    rim_c = rc("coolwhite", 3) if (x < 24 and y < 16) else rc("kuro", 4)
                    if dist >= 10.2:
                        rim_c = rc("ibushi", 0)
                    base.px(x, y, rim_c)
                elif dist >= 8.7:
                    # Visible smooth-bored thickness of the 3/4 stone wall
                    band = (x + y) % 4
                    base.px(x, y, rc("stone", 3) if (y <= 8 and x > 24) else rc("kuro", 3 if band > 0 else 2))
                else:
                    base.px(x, y, rc("ink", 1 if (x + y) % 2 == 0 else 0))

    # Crisp dark stone contour along the newly exposed top wall cut edges (x=13..16 & x=31..34)
    for x in range(13, 35):
        for y in range(2, 13):
            if base.get(x, y)[3] != 0 and y > 2 and base.get(x, y - 1)[3] == 0:
                base.px(x, y, rc("ibushi", 0))

    # Radial stress fractures & fallen scorched rubble chunks in static outer columns
    base.line(13, 11, 10, 9, rc("ibushi", 0))
    base.line(13, 19, 11, 21, rc("ibushi", 0))
    base.line(34, 12, 37, 10, rc("ibushi", 0))
    base.line(34, 19, 36, 22, rc("ibushi", 0))
    for rx, ry, rw in ((11, 27, 3), (14, 28, 2), (32, 28, 3), (36, 27, 2)):
        base.rect(rx, ry, rx + rw - 1, ry + 1, rc("stone", 3))
        base.px(rx, ry, rc("stone", 5))
        base.px(rx + rw - 1, ry + 1, rc("ibushi", 0))

    # 3. 12-Frame Collapsing Dark-Gravity Orb & Vortex Arms in (1,0)/(1,1) ONLY (x=16..31)
    frames: list[Canvas] = []
    ocx, ocy = 23.5, 14.0
    radii = [3.9, 4.3, 4.6, 4.1, 3.2, 2.5, 2.9, 3.7, 4.2, 3.8, 3.3, 3.6]

    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        r_orb = radii[f]

        # Curved inward-spiraling dark-violet & pale-silver vortex arms (NO straight slash!)
        for arm_i in range(3):
            base_ang = -phase * 1.5 + arm_i * (2.0 * math.pi / 3.0)
            for step in range(9):
                t = step / 8.0
                sr = r_orb + 0.4 + t * 3.4
                sang = base_ang + t * 1.65
                sx = int(round(ocx + math.cos(sang) * sr))
                sy = int(round(ocy + math.sin(sang) * sr * 0.88))
                if 16 <= sx <= 31 and 4 <= sy <= 25:
                    if t < 0.35:
                        c_arm = rc("coolwhite", 5)
                    elif t < 0.70:
                        c_arm = rc("ink", 2) if arm_i == 2 else rc("coolwhite", 3)
                    else:
                        c_arm = rc("kuro", 2)
                    cv.px(sx, sy, c_arm)

        # Ultra-dense pitch-dark singularity sphere + broken crescent lensing highlights
        for y in range(7, 22):
            for x in range(16, 32):
                dx = x - ocx
                dy = y - ocy
                dist = math.hypot(dx, dy)
                if dist <= r_orb:
                    if dist >= r_orb - 0.85:
                        # Subtle broken crescent accretion rim (bright on spinning arcs, dark elsewhere)
                        ang = math.atan2(dy, dx) + phase
                        arc_w = math.sin(ang * 2.0)
                        if arc_w > 0.62:
                            cv.px(x, y, rc("white", 6) if arc_w > 0.88 else rc("coolwhite", 4))
                        elif arc_w > 0.15:
                            cv.px(x, y, rc("ink", 2))
                        else:
                            cv.px(x, y, rc("kuro", 0))
                    else:
                        # Abyssal black-violet singularity interior (zero #000000!)
                        cv.px(x, y, rc("ink", 0) if (x + y) % 3 else rc("kuro", 0))

        # Violent implosion flash pinpoint at minimum radius (frames 5 & 6)
        if f in (5, 6):
            draw_sparkle(cv, 23 + (f - 5), 14, 2 if f == 5 else 1, core=rc("white", 6), arm=rc("coolwhite", 4))

        # Jagged micro-discharge arcs snapping to sheared stone rim inside x=16..31, y=5..25
        arc_targets = [(17, 10), (30, 9), (17, 19), (30, 20), (20, 23), (27, 23)]
        ax, ay = arc_targets[f % len(arc_targets)]
        sx = int(round(ocx + (1 if ax > ocx else -1) * (r_orb + 0.4)))
        sy = int(round(ocy + (1 if ay > ocy else -1) * (r_orb * 0.5)))
        mx = max(16, min(31, (sx + ax) // 2 + ((f % 3) - 1)))
        my = max(5, min(25, (sy + ay) // 2 - 1))
        cv.line(sx, sy, mx, my, rc("coolwhite", 4))
        cv.line(mx, my, ax, ay, rc("ink", 2))
        cv.px(mx, my, rc("white", 6))

        frames.append(cv)

    _assert_static_cells("bd-v6-black-hole-spell-scorch", frames, {(1, 0), (1, 1)})
    return frames


# ==============================================================================
# Batch Entrypoint & Optional 4x QA Sheet Renderer
# ==============================================================================


KIT_BUILDERS = [
    ("bd-v6-bld-ruined-king-tomb-entry", build_ruined_king_tomb_entry),
    ("bd-v6-clone-mirror-chamber-core", build_clone_mirror_chamber_core),
    ("bd-v6-golem-escape-bottle-altar", build_golem_escape_bottle_altar),
    ("bd-v6-ancient-elf-flower-throne", build_ancient_elf_flower_throne),
    ("bd-v6-labyrinth-gargoyle-statue", build_labyrinth_gargoyle_statue),
    ("bd-v6-black-hole-spell-scorch", build_black_hole_spell_scorch),
]


def _render_qa_sheet(out_path: Path) -> None:
    """Render a 4x nearest-neighbor checkerboard QA contact sheet showing piece + f2, f5, f8."""
    scale = 4
    pad = 12
    sample_frames = (0, 3, 5, 8)
    rows_imgs: list[Image.Image] = []
    max_w = 0
    for kit_id, _ in KIT_BUILDERS:
        f_imgs = [
            Image.open(KIT_FRAMES_DIR / f"{kit_id}-f{fi}.png").convert("RGBA")
            for fi in sample_frames
        ]
        p_img = Image.open(PIECES_DIR / f"{kit_id}.png").convert("RGBA")
        all_imgs = [p_img] + f_imgs
        up_imgs = [im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST) for im in all_imgs]
        row_w = sum(im.width for im in up_imgs) + pad * (len(up_imgs) + 1)
        row_h = max(im.height for im in up_imgs) + pad * 2
        row_cv = Image.new("RGBA", (row_w, row_h), (34, 32, 46, 255))
        x_cur = pad
        for up in up_imgs:
            chk = Image.new("RGBA", up.size, (48, 46, 62, 255))
            for cy in range(0, up.height, 8):
                for cx in range(0, up.width, 8):
                    if ((cx // 8) + (cy // 8)) % 2 == 0:
                        chk.paste((60, 58, 76, 255), (cx, cy, min(up.width, cx + 8), min(up.height, cy + 8)))
            chk.alpha_composite(up)
            row_cv.paste(chk, (x_cur, pad))
            x_cur += up.width + pad
        rows_imgs.append(row_cv)
        max_w = max(max_w, row_w)

    total_h = sum(r.height for r in rows_imgs) + pad
    sheet = Image.new("RGBA", (max_w, total_h), (24, 22, 34, 255))
    y_cur = pad // 2
    for r in rows_imgs:
        sheet.paste(r, (0, y_cur))
        y_cur += r.height
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all() -> None:
    """Build, validate, and save all 6 W06 sprites (`pv=0, av=0, #000000=0`)."""
    for kit_id, builder in KIT_BUILDERS:
        frames = builder()
        save_png_kit(kit_id, frames, rep_frame=2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build W06 sprites for beodeul-ogv2-v6")
    parser.add_argument("--qa", type=Path, default=None, help="Optional 4x QA sheet path")
    parser.add_argument("--no-qa", action="store_true", help="Skip QA sheet output")
    args = parser.parse_args()
    build_all()
    if not args.no_qa and args.qa:
        _render_qa_sheet(args.qa)
        print(f"[ogv2-v6] QA sheet -> {args.qa}")
