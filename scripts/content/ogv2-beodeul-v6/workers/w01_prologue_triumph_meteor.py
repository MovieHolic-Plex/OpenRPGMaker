#!/usr/bin/env python3
"""Worker W01 — Chapter 1 Prologue, Royal Triumph & Era-Passing Landmarks (`beodeul-ogv2-v6`).

Sculpts 6 animated 16px-grid 3/4 pixel-art kits locked 100% to `fable-city.json`:
1. `bd-v6-meteor-viewing-hill`      (3x2 = 48x32px, 12f)
2. `bd-v6-triumphal-flower-arch`    (4x3 = 64x48px,  8f, walk-through center aisle (1,2),(2,2) clear)
3. `bd-v6-demon-lord-broken-throne` (4x3 = 64x48px, 12f)
4. `bd-v6-sundial-century-clock`    (2x2 = 32x32px, 12f)
5. `bd-v6-bld-old-priest-cottage`   (5x5 = 80x80px,  8f, door at (2,4))
6. `bd-v6-coastal-sunrise-bell`     (2x3 = 32x48px,  8f)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    TRANSPARENT,
    Canvas,
    draw_foliage_cluster,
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


def _count_static_cells(frames: list[Canvas]) -> tuple[int, int]:
    """Return `(static_cells, total_cells)` across all frames on 16x16 grid."""
    gw, gh = frames[0].w // 16, frames[0].h // 16
    static_n = 0
    for cy in range(gh):
        for cx in range(gw):
            ref = [
                frames[0].buf[cy * 16 + dy][cx * 16 : cx * 16 + 16]
                for dy in range(16)
            ]
            same = True
            for f in frames[1:]:
                cur = [
                    f.buf[cy * 16 + dy][cx * 16 : cx * 16 + 16]
                    for dy in range(16)
                ]
                if cur != ref:
                    same = False
                    break
            if same:
                static_n += 1
    return static_n, gw * gh


# ==============================================================================
# 1. bd-v6-meteor-viewing-hill (3x2 = 48x32px, 12 frames)
# ==============================================================================


def build_meteor_viewing_hill() -> list[Canvas]:
    """Grassy knoll with woven plaid picnic blanket, wicker basket, warm lantern & brass
    stargazing telescope (`y=15..31` 100% static) beneath 3 diagonal cyan-gold meteors (`y=1..14`).
    """
    w, h, n_frames = 48, 32, 12
    base = Canvas(w, h)

    # Grounded hill shadow at bottom edge (strictly y >= 26)
    draw_ground_shadow(base, 23.5, 28.5, 21.5, 3.0, outer=rc("foliage", 0), inner=rc("ink", 0))

    # Sculpt rounded 3/4 grassy viewing knoll (x=2..45, y=18..30)
    for y in range(18, 31):
        dy_norm = (y - 24.5) / 6.8
        half_span = 21.8 * math.sqrt(max(0.0, 1.0 - dy_norm * dy_norm * 0.72))
        x0 = max(2, int(round(23.5 - half_span)))
        x1 = min(45, int(round(23.5 + half_span)))
        for x in range(x0, x1 + 1):
            is_top_rim = y == 18 or x in (x0, x1)
            is_bot_rim = y >= 29
            gh = hash2d(x // 2, y, 311)
            ph = hash2d(x, y, 317)
            if is_bot_rim:
                c = rc("foliage", 0 if x > 24 else 1)
            elif is_top_rim:
                c = rc("foliage", 1 if x < 26 else 0)
            else:
                light = -(x - 22) * 0.12 - (y - 21) * 0.35
                if light > 0.8:
                    c = rc("lawn", 4 if (gh % 3) else 5)
                elif light > -0.6:
                    c = rc("lawn", 3 if (gh % 2 == 0) else 2)
                else:
                    c = rc("foliage", 2 if (ph % 3) else 1)
                if (ph % 13) == 0 and y < 28:
                    c = rc("moss", 3)
            base.px(x, y, c)

    # Small mossy fieldstone outcrop on left & right hill shoulders (y >= 21)
    for sx, sy, sw, sh in ((3, 24, 5, 4), (40, 25, 5, 4)):
        for dy in range(sh):
            for dx in range(sw):
                if (dx in (0, sw - 1) and dy == 0):
                    continue
                edge = dx in (0, sw - 1) or dy in (0, sh - 1)
                idx = 1 if edge else (5 if dy == 1 and dx < sw - 2 else 3)
                base.px(sx + dx, sy + dy, rc("stone", idx))
    # Tiny meadow night-blossoms on turf (static, y >= 20)
    for fx, fy, fc in ((5, 22, rc("glass", 5)), (33, 28, rc("white", 5)), (43, 23, rc("glass", 6))):
        base.px(fx, fy, fc)
        base.px(fx, fy + 1, rc("foliage", 4))

    # Woven tartan plaid picnic blanket in 3/4 perspective (x=6..30, y=19..28)
    for y in range(19, 29):
        skew = (28 - y) // 3
        bx0 = 7 + skew
        bx1 = 29 + skew // 2
        for x in range(bx0, bx1 + 1):
            u = x - bx0
            v = y - 19
            border = y in (19, 28) or x in (bx0, bx1)
            if border:
                c = rc("red", 0 if y == 28 or x == bx1 else 1)
            else:
                stripe_u = u % 5
                stripe_v = v % 4
                if stripe_u == 2 and stripe_v == 2:
                    c = rc("cream", 6)
                elif stripe_u == 2 or stripe_v == 2:
                    c = rc("cream", 4 if u + v < 18 else 3)
                elif stripe_u == 0 or stripe_v == 0:
                    c = rc("blue", 2 if u > 12 else 3)
                else:
                    c = rc("red", 3 if (u + v) % 2 == 0 else 2)
                # Warm static lantern light pool around (24, 23)
                dist_l = math.hypot(x - 24.5, (y - 23.0) * 1.3)
                if dist_l < 4.2 and c in (rc("red", 2), rc("red", 3)):
                    c = rc("red", 4)
                elif dist_l < 3.6 and c in (rc("cream", 3), rc("cream", 4)):
                    c = rc("yellow", 4)
            base.px(x, y, c)

    # Cream blanket tassels along bottom & right hem (y=29, static)
    for tx in range(8, 30, 2):
        base.px(tx, 29, rc("cream", 4))
        base.px(tx + 1, 29, rc("cream", 1))

    # Rolled travel cushion & star-chart scroll on blanket left (x=15..20, y=19..22)
    for x in range(15, 21):
        base.px(x, 19, rc("cream", 2))
        base.px(x, 20, rc("cream", 5 if x < 19 else 4))
        base.px(x, 21, rc("cream", 3))
    base.px(17, 20, rc("red", 3))
    base.px(18, 20, rc("yellow", 4))

    # Wicker picnic basket on left of blanket (x=8..15, y=16..23 — strictly y >= 16!)
    base.rect(8, 18, 15, 23, rc("cedar", 3))
    for y in range(18, 24):
        for x in range(8, 16):
            if x in (8, 15) or y == 23:
                base.px(x, y, rc("wood", 0 if y == 23 or x == 15 else 1))
            else:
                weave = (x + y) % 2
                base.px(x, y, rc("cedar", 4 if weave == 0 and x < 13 else 2))
    # Lid, folded white-and-red cloth napkin & arched handle (y=16..18)
    base.hline(8, 15, 18, rc("wood", 1))
    base.hline(8, 15, 17, rc("cedar", 5))
    base.hline(9, 14, 16, rc("cedar", 2))
    base.px(11, 16, rc("wood", 0))
    base.px(12, 16, rc("wood", 0))
    # Peeking cloth corner & warm flask
    base.px(9, 18, rc("white", 6))
    base.px(10, 18, rc("white", 5))
    base.px(13, 18, rc("red", 4))

    # Glowing brass lantern on blanket right-center (x=23..27, y=18..24 — strictly y >= 18)
    base.hline(24, 26, 18, rc("cha", 2))
    base.hline(23, 27, 19, rc("cha", 4))
    base.px(24, 19, rc("yellow", 4))
    for ly in range(20, 23):
        base.px(23, ly, rc("cha", 1))
        base.px(24, ly, rc("yellow", 5 if ly == 21 else 4))
        base.px(25, ly, rc("white", 6 if ly == 21 else 5))
        base.px(26, ly, rc("orange", 4))
        base.px(27, ly, rc("cha", 1))
    base.hline(23, 27, 23, rc("cha", 3))
    base.hline(24, 26, 24, rc("cha", 0))

    # Brass tripod stargazing telescope on right knoll (x=30..43, y=15..28 — strictly y >= 15!)
    # Three dark-wood tripod legs with brass foot ferrules
    base.line(36, 20, 31, 27, rc("wood", 1))
    base.line(37, 20, 32, 27, rc("wood", 3))
    base.line(37, 20, 37, 28, rc("wood", 2))
    base.line(38, 20, 42, 27, rc("wood", 0))
    base.line(37, 20, 41, 27, rc("wood", 2))
    for fx, fy in ((31, 27), (37, 28), (42, 27)):
        base.px(fx, fy, rc("yellow", 3))
        base.px(fx, fy + 1, rc("wood", 0))

    # Brass equatorial mount & counterweight (x=35..38, y=18..21)
    base.rect(35, 19, 38, 20, rc("cha", 3))
    base.px(36, 19, rc("yellow", 4))
    base.px(35, 21, rc("steel", 2))

    # Inclined polished brass optical tube aimed skyward up-left (from eyepiece (42,20) to dew-shield (30,15))
    tube_pts = [
        (30, 15), (31, 15), (32, 16), (33, 16), (34, 17), (35, 17),
        (36, 18), (37, 18), (38, 19), (39, 19), (40, 20), (41, 20),
    ]
    for idx_t, (tx, ty) in enumerate(tube_pts):
        is_hood = idx_t <= 2
        is_ring = idx_t in (3, 8)
        top_c = rc("yellow", 5 if is_hood or is_ring else 4)
        mid_c = rc("yellow", 3 if not is_ring else 4)
        bot_c = rc("cha", 2 if not is_hood else 1)
        if ty >= 15:
            base.px(tx, ty, top_c)
        if ty + 1 <= 31:
            base.px(tx, ty + 1, mid_c)
        if ty + 2 <= 31 and idx_t <= 9:
            base.px(tx, ty + 2, bot_c)
    # Objective cyan glass lens glint at (30, 16) & brass eyepiece at (42, 20..21)
    base.px(30, 16, rc("glass", 6))
    base.px(31, 16, rc("glass", 4))
    base.px(42, 20, rc("cha", 2))
    base.px(42, 21, rc("yellow", 3))
    base.px(43, 21, rc("cha", 0))

    # Static faint background stars in upper sky (y=2..13)
    static_stars = [(6, 4), (17, 2), (28, 3), (42, 5), (12, 11), (37, 12)]
    for sx, sy in static_stars:
        base.px(sx, sy, rc("glass", 4))

    # Animate 12 frames: 3 staggered cyan-gold meteors + twinkling starlight strictly in y=1..14!
    meteor_defs = [
        # (x_start, y_start, dx, dy, phase_offset, tail_len, warm_gold)
        (41.0, 2.0, -24.0, 8.5, 0.00, 9, True),
        (29.0, 1.5, -21.0, 9.0, 0.36, 8, False),
        (43.0, 5.0, -20.0, 7.5, 0.68, 7, True),
    ]
    twinkles = [(9, 3, 0), (23, 2, 4), (35, 3, 8), (19, 10, 6)]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()

        # Twinkling constellation stars (strictly y=1..13)
        for tx, ty, off in twinkles:
            ph_t = (f + off) % 12
            if ph_t in (0, 1):
                cv.px(tx, ty, rc("white", 6))
                if ph_t == 0:
                    for ddx, ddy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        ny = ty + ddy
                        if 1 <= ny <= 14 and 4 <= tx + ddx <= 43:
                            cv.px(tx + ddx, ny, rc("glass", 5))
            elif ph_t in (2, 11):
                cv.px(tx, ty, rc("yellow", 4))

        # 3 diagonal shooting-star meteor streaks across x=4..43, y=1..14
        for x0, y0, vx, vy, p_off, t_len, is_gold in meteor_defs:
            prog = ((f / n_frames) + p_off) % 1.0
            if prog > 0.84:
                # Brief afterglow sparkle before next meteor enters
                rem_x = int(round(x0 + vx * 0.82))
                rem_y = int(round(y0 + vy * 0.82))
                if 4 <= rem_x <= 43 and 1 <= rem_y <= 14:
                    cv.px(rem_x, rem_y, rc("glass", 5 if prog < 0.92 else 3))
                continue

            t_flight = prog / 0.84
            hx = x0 + vx * t_flight
            hy = y0 + vy * t_flight
            ux = -vx / math.hypot(vx, vy)
            uy = -vy / math.hypot(vx, vy)

            # Draw tapering cyan-gold wake from tail to head
            for step in range(t_len, -1, -1):
                px_x = int(round(hx + ux * step))
                px_y = int(round(hy + uy * step))
                if not (4 <= px_x <= 43 and 1 <= px_y <= 14):
                    continue
                if step == 0:
                    cv.px(px_x, px_y, rc("white", 6))
                    # Crisp 4-neighbor star head flare within sky bounds
                    for fdx, fdy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = px_x + fdx, px_y + fdy
                        if 4 <= nx <= 43 and 1 <= ny <= 14:
                            cv.px(nx, ny, rc("yellow", 5) if is_gold else rc("glass", 6))
                elif step <= 2:
                    cv.px(px_x, px_y, rc("yellow", 5 if step == 1 else 4) if is_gold else rc("glass", 6))
                elif step <= 5:
                    cv.px(px_x, px_y, rc("glass", 5 if step <= 4 else 4))
                else:
                    if (step + f) % 2 == 0:
                        cv.px(px_x, px_y, rc("glass", 3) if not is_gold else rc("blue", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 2. bd-v6-triumphal-flower-arch (4x3 = 64x48px, 8 frames)
# ==============================================================================


def build_triumphal_flower_arch() -> list[Canvas]:
    """Classical white-limestone royal triumphal arch with white & sky-blue celebration
    blossom garlands and fluttering golden-crimson ribbons (`x=16..47, y=32..47` 100% clear!).
    """
    w, h, n_frames = 64, 48, 8
    base = Canvas(w, h)

    # Grounded shadows strictly under left & right piers (NEVER inside x=16..47, y=32..47!)
    draw_ground_shadow(base, 9.0, 45.5, 6.8, 2.0, outer=rc("pavement", 1), inner=rc("stone", 0))
    draw_ground_shadow(base, 54.0, 45.5, 6.8, 2.0, outer=rc("pavement", 1), inner=rc("stone", 0))

    # Sculpt symmetric fluted white-limestone piers (left: x=3..15, right: x=48..60, y=16..45)
    for px0 in (3, 48):
        px1 = px0 + 12
        # Carved limestone plinth base (y=39..45)
        fill_ashlar(base, px0, 40, px1, 45, ramp="white", base=4, course_h=3, block_w=6, seed=px0 + 7)
        base.hline(px0, px1, 39, rc("yellow", 4))
        base.hline(px0 + 1, px1 - 1, 40, rc("yellow", 5))
        base.hline(px0, px1, 41, rc("cha", 3))
        base.frame(px0, 39, px1, 45, rc("white", 0))

        # Fluted classical column shaft (x=px0+1..px1-1, y=20..38)
        for y in range(20, 39):
            for x in range(px0 + 1, px1):
                rel = x - (px0 + 1)
                if rel in (0, 10):
                    c = rc("white", 0 if rel == 10 else 1)
                elif rel in (2, 5, 8):
                    # Fluted vertical groove
                    c = rc("coolwhite", 2 if rel < 6 else 1)
                elif rel < 5:
                    c = rc("white", 6 if (y % 6 != 0) else 5)
                else:
                    c = rc("white", 4 if rel < 8 else 3)
                if y in (26, 32) and rel not in (0, 10):
                    # Subtle stone drum joint
                    c = rc("white", 2 if rel >= 5 else 4)
                base.px(x, y, c)

        # Golden Corinthian/Ionic capital (x=px0..px1, y=16..19)
        base.rect(px0, 16, px1, 19, rc("yellow", 3))
        base.hline(px0, px1, 16, rc("cha", 1))
        base.hline(px0 + 1, px1 - 1, 17, rc("yellow", 5))
        base.hline(px0 + 2, px1 - 2, 18, rc("yellow", 4))
        base.hline(px0 + 1, px1 - 1, 19, rc("cha", 3))
        # Carved corner volutes
        for vx in (px0, px0 + 1, px1 - 1, px1):
            base.px(vx, 17, rc("yellow", 4))
            base.px(vx, 18, rc("cha", 2))
        base.px(px0, 19, rc("cha", 0))
        base.px(px1, 19, rc("cha", 0))

        # Pier-base floral planter garland (strictly within x=2..15 and x=48..61, y=42..46)
        draw_foliage_cluster(base, px0 + 4, 44, 3, ramp="foliage", seed=px0 + 19)
        draw_foliage_cluster(base, px0 + 9, 44, 3, ramp="foliage", seed=px0 + 31)
        for bx, by, bc in (
            (px0 + 3, 43, rc("white", 6)),
            (px0 + 6, 44, rc("glass", 6)),
            (px0 + 10, 43, rc("white", 6)),
            (px0 + 8, 45, rc("blue", 4)),
        ):
            base.px(bx, by, bc)

    # Clear accidental foliage spillover into center aisle (1,2),(2,2)
    base.clear_rect(16, 32, 47, 47)

    # Upper classical entablature, arched pediment & radial limestone arch (y=2..24)
    # 1) Arched pediment & royal azure tympanum (y=3..12)
    for x in range(4, 60):
        dx = (x - 31.5) / 28.5
        top_y = int(round(3.0 + 7.5 * (dx * dx)))
        for y in range(top_y, 13):
            if y == top_y:
                base.px(x, y, rc("white", 0))
            elif y <= top_y + 2:
                # Carved pediment raking cornice with sunlit blocks
                joint = (x % 4 == 0)
                base.px(x, y, rc("white", 3 if joint else (6 if x < 34 else 5)))
            else:
                # Royal azure recessed tympanum with golden sunburst filigree
                base.px(x, y, rc("navy", 2 if (x + y) % 3 else 3))

    # Golden triumphal sun-emblem inside tympanum (x=23..40, y=6..11) & crown finial (y=1..4)
    base.hline(23, 40, 9, rc("yellow", 4))
    base.vline(31, 5, 11, rc("yellow", 5))
    base.vline(32, 5, 11, rc("yellow", 4))
    base.disc(31.5, 9.0, 2.1, rc("yellow", 5))
    base.px(31, 9, rc("white", 6))
    for rx, ry in ((26, 7), (37, 7), (25, 10), (38, 10)):
        base.px(rx, ry, rc("yellow", 4))
    # Pediment peak golden crest (y=1..4)
    base.rect(30, 2, 33, 4, rc("yellow", 4))
    base.hline(31, 32, 1, rc("yellow", 5))
    base.px(29, 3, rc("yellow", 3))
    base.px(34, 3, rc("cha", 3))

    # 2) Horizontal dentil frieze cornice (x=2..61, y=12..15)
    fill_stone_top(base, 2, 12, 61, 15, ramp="white", base=5, slab_w=6, slab_h=3, seed=88)
    for gx in range(7, 58, 6):
        base.px(gx, 13, rc("yellow", 4))
        base.px(gx + 1, 13, rc("cha", 3))

    # 3) Spandrels & radial carved arch ring over center span (x=14..49, y=15..24)
    # Arch soffit curve: at x=16/47 -> y=24; at x=31.5 -> y=16.5
    for x in range(14, 50):
        nd = (x - 31.5) / 17.5
        soffit_y = int(round(16.5 + 8.0 * (nd * nd)))
        extrados_y = soffit_y - 4
        for y in range(15, soffit_y + 1):
            if y == soffit_y:
                base.px(x, y, rc("white", 0))
            elif y == soffit_y - 1:
                base.px(x, y, rc("white", 2 if x > 32 else 3))
            elif y >= extrados_y:
                # Radial voussoir wedge blocks
                ang = int(round(math.atan2(26 - y, x - 31.5) * 9.5))
                if ang % 2 == 0:
                    base.px(x, y, rc("white", 6 if x < 34 else 5))
                else:
                    base.px(x, y, rc("white", 4 if x < 34 else 3))
            else:
                # Recessed spandrel masonry
                base.px(x, y, rc("coolwhite", 3 if (x + y) % 2 == 0 else 2))

    # Central carved golden keystone at arch crown (x=29..34, y=14..17)
    base.rect(29, 14, 34, 17, rc("yellow", 4))
    base.frame(29, 14, 34, 17, rc("cha", 2))
    base.rect(30, 15, 33, 16, rc("yellow", 5))
    base.px(31, 15, rc("white", 6))

    # Lush celebration flower garlands draped across arch shoulders & capitals (static!)
    garland_nodes = [
        (8, 12, 5), (14, 14, 4), (20, 13, 3),
        (55, 12, 5), (49, 14, 4), (43, 13, 3),
        (26, 12, 2), (37, 12, 2),
    ]
    for gx, gy, gr in garland_nodes:
        draw_foliage_cluster(base, gx, gy, gr, ramp="foliage", seed=gx * 7 + gy)

    # Trailing ivy vines down outer piers (strictly x <= 14 and x >= 49)
    for vy in range(17, 31):
        lx = 6 + int(round(math.sin(vy * 0.6) * 1.2))
        rx = 57 - int(round(math.sin(vy * 0.6 + 1.0) * 1.2))
        base.px(lx, vy, rc("foliage", 2 if vy % 2 else 4))
        base.px(rx, vy, rc("foliage", 1 if vy % 2 else 3))

    # Crisp white & radiant sky-blue celebration blossoms studded across the garlands
    blossoms = [
        (6, 10, True), (10, 13, False), (13, 11, True), (16, 15, False), (20, 12, True),
        (25, 12, False), (38, 12, False), (43, 12, True), (47, 15, False), (50, 11, True),
        (53, 13, False), (57, 10, True),
    ]
    for bx, by, is_blue in blossoms:
        petal = rc("glass", 6) if is_blue else rc("white", 6)
        shade = rc("blue", 4) if is_blue else rc("coolwhite", 4)
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            base.px(bx + dx, by + dy, petal if dx + dy <= 0 else shade)
        base.px(bx, by, rc("yellow", 5) if not is_blue else rc("white", 6))

    # Golden rosette clasps where the two silk celebration ribbons hang:
    # Left ribbon anchor at (18, 18..19) in cell (1,1); Right at (45, 18..19) in cell (2,1)
    for rx_c in (18, 45):
        base.rect(rx_c - 1, 18, rx_c + 1, 19, rc("yellow", 4))
        base.px(rx_c, 18, rc("yellow", 5))
        base.px(rx_c - 1, 19, rc("cha", 2))
        base.px(rx_c + 1, 19, rc("cha", 2))

    # Animate 8 frames: ONLY cells (1,1) [x=16..31, y=16..31] and (2,1) [x=32..47, y=16..31]!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        for side_idx, anchor_x in enumerate((18, 45)):
            min_x = 16 if side_idx == 0 else 43
            max_x = 20 if side_idx == 0 else 47
            for ry in range(20, 31):
                t = (ry - 20) / 10.0
                wave = math.sin(phase - t * 2.7 + side_idx * 0.9) * (1.35 * (t ** 1.1))
                cx_r = anchor_x + wave
                ix = max(min_x + 1, min(max_x - 1, int(round(cx_r))))

                if ry <= 28:
                    # 3px wide golden-trimmed crimson silk ribbon
                    cv.px(ix - 1, ry, rc("yellow", 4 if ry % 2 == 0 else 3))
                    cv.px(ix, ry, rc("red", 4 if math.cos(phase - t * 2.7) > 0 else 3))
                    cv.px(ix + 1, ry, rc("maple", 1) if ry > 24 else rc("yellow", 3))
                elif ry == 29:
                    # Swallowtail notch split
                    cv.px(ix - 1, ry, rc("red", 3))
                    cv.px(ix + 1, ry, rc("red", 2))
                else:
                    # Gold tassel tips at y=30
                    cv.px(ix - 1, ry, rc("yellow", 5))
                    cv.px(ix + 1, ry, rc("yellow", 4))

        # Subtle floating blossom sparkle inside arch vault (strictly inside x=16..47, y=19..29)
        sp_pos = [
            (23, 21, 0), (40, 22, 4), (31, 20, 2), (27, 26, 6), (36, 25, 1),
        ]
        for sx, sy, soff in sp_pos:
            st = (f + soff) % 8
            if st == 0:
                cv.px(sx, sy, rc("white", 6))
            elif st == 1:
                cv.px(sx, sy, rc("glass", 6))

        # Guarantee center walk-through aisle (1,2),(2,2) = x=16..47, y=32..47 is 100% transparent
        cv.clear_rect(16, 32, 47, 47)
        frames.append(cv)

    return frames


# ==============================================================================
# 3. bd-v6-demon-lord-broken-throne (4x3 = 64x48px, 12 frames)
# ==============================================================================


def build_demon_lord_broken_throne() -> list[Canvas]:
    """Shattered black-obsidian & crimson-carpeted dais with diagonally cleaved horned
    throne & broken dark-stone pillars; diagonal sunbeam & golden motes shimmer in `x=16..47, y=0..31`.
    """
    w, h, n_frames = 64, 48, 12
    base = Canvas(w, h)

    # Wide grounded shadow beneath ruined dais (y=44..47)
    draw_ground_shadow(base, 31.5, 44.5, 29.0, 3.0, outer=rc("pavement", 0), inner=rc("kuro", 0))

    # 3-tier shattered black-obsidian & dark-basalt stepped dais (y=30..45, x=3..60)
    dais_tiers = [
        (3, 39, 60, 45, 2),
        (7, 34, 56, 39, 3),
        (12, 29, 51, 34, 3),
    ]
    for x0, y0, x1, y1, b_idx in dais_tiers:
        for y in range(y0, y1 + 1):
            is_top_plane = y <= y0 + 2
            for x in range(x0, x1 + 1):
                # Cracked missing right-front corner on bottom step
                if y0 == 39 and x > 55 and (x + y) > 99:
                    continue
                if x in (x0, x1) or y == y1:
                    c = rc("kuro", 0)
                elif y == y0:
                    c = rc("kawara", 4 if x < 34 else 3)
                elif is_top_plane:
                    h_s = hash2d(x // 5, y, 501)
                    c = rc("kuro", b_idx + 1 if (h_s % 3 == 0) else b_idx)
                else:
                    joint = (x % 7 == 0)
                    c = rc("kuro", 1 if joint else 2)
                base.px(x, y, c)

    # Torn royal-crimson & tarnished-gold throne runner carpet down center steps (x=22..41, y=30..45)
    for y in range(30, 46):
        # Frayed torn right/bottom edges
        fray = hash2d(0, y, 521) % 3
        cx0 = 22 + (1 if y > 42 and fray == 0 else 0)
        cx1 = 41 - (fray if y > 40 else 0)
        for x in range(cx0, cx1 + 1):
            if y == 45 and (x * 3 + y) % 4 == 0:
                continue
            if x in (cx0, cx1):
                c = rc("maple", 0)
            elif x in (cx0 + 1, cx1 - 1):
                c = rc("cha", 4 if y in (30, 34, 39) else 3)
            else:
                step_lip = y in (34, 39)
                step_riser = y in (35, 36, 40, 41)
                if step_lip:
                    c = rc("red", 4 if x < 33 else 3)
                elif step_riser:
                    c = rc("maple", 1 if x > 33 else 2)
                else:
                    c = rc("red", 2 if (x + y) % 5 else 3)
            base.px(x, y, c)

    # Left & right shattered dark-stone pillars (strictly in outer columns or static base)
    # Left broken pillar: x=6..14, y=15..38
    for y in range(15, 39):
        # Jagged diagonal fracture top from (6,19) up to (11,15) down to (14,18)
        top_lim = 15 + abs(x_mid := 10 - 10)  # computed per x below
        for x in range(6, 15):
            jag = 15 + abs(x - 10)
            if y < jag:
                continue
            if y == jag:
                base.px(x, y, rc("kawara", 5 if x <= 10 else 3))
            elif y == jag + 1:
                base.px(x, y, rc("kawara", 4 if x < 11 else 2))
            elif x in (6, 14) or y == 38:
                base.px(x, y, rc("kuro", 0))
            elif y >= 35:
                base.px(x, y, rc("kuro", 3 if x < 11 else 2))
            else:
                flute = (x - 6) in (2, 5)
                base.px(x, y, rc("kuro", 1 if flute else (4 if x < 10 else 2)))

    # Right broken pillar stump: x=49..57, y=20..38
    for y in range(20, 39):
        for x in range(49, 58):
            jag = 20 + ((x - 49) // 2)
            if y < jag:
                continue
            if y == jag:
                base.px(x, y, rc("kawara", 4 if x < 54 else 3))
            elif x in (49, 57) or y == 38:
                base.px(x, y, rc("kuro", 0))
            elif y >= 35:
                base.px(x, y, rc("kuro", 3 if x < 53 else 1))
            else:
                flute = (x - 49) in (2, 5)
                base.px(x, y, rc("kuro", 1 if flute else (3 if x < 53 else 2)))

    # Fallen cleaved obsidian horn & rubble on right/left dais (static, y >= 34)
    # Fallen right horn shard at x=44..52, y=35..41
    horn_shard = [(44, 39), (47, 35), (52, 37), (49, 41)]
    base.poly(horn_shard, rc("kuro", 2))
    base.line(44, 39, 47, 35, rc("kawara", 5))
    base.line(47, 35, 52, 37, rc("kawara", 4))
    base.line(44, 39, 49, 41, rc("kuro", 0))
    # Left fallen stone drum at x=4..10, y=39..43
    base.rect(4, 40, 9, 43, rc("kuro", 2))
    base.hline(5, 8, 40, rc("kawara", 4))
    base.frame(4, 40, 9, 43, rc("kuro", 0))

    # Colossal diagonally cleaved horned obsidian throne (x=19..44, y=4..35)
    for y in range(4, 35):
        for x in range(19, 45):
            # Jagged hero-blade diagonal cleave slicing away upper-right spire & horn:
            jag_step = 1.2 if ((x // 3) % 2 == 0) else -0.6
            cleave_y = 8.5 + (x - 25) * 0.78 + jag_step
            if x >= 26 and y < cleave_y:
                continue

            # Sculpt outer silhouette of high-backed gothic throne + sweeping left obsidian horn
            in_body = False
            if 24 <= y <= 34 and 20 <= x <= 43:
                in_body = True
            elif 14 <= y < 24 and 22 <= x <= 41:
                in_body = True
            elif 4 <= y < 14:
                # Sweeping curved left demonic horn rising from shoulder (21..27, 13) to tip (19..21, 4)
                curve_shift = int(round(((13 - y) ** 1.25) * 0.22))
                horn_left = 22 - curve_shift
                horn_right = 26 - curve_shift // 2 + (y - 4) // 3
                if horn_left <= x <= horn_right:
                    in_body = True
                # Jagged gothic central crown spire before cleave scar
                if y >= 7 and 25 <= x <= 32 and abs(x - 28) <= (y - 6):
                    in_body = True

            if not in_body:
                continue

            on_cleave = x >= 26 and (y - cleave_y) < 1.7
            if on_cleave:
                c = rc("kawara", 5 if (x % 2 == 0) else 3)
            elif x in (20, 43) and y >= 24 or y == 34:
                c = rc("kuro", 0)
            elif 17 <= y <= 26 and 26 <= x <= 37:
                # Recessed dark-crimson tufted royal backrest with diagonal slash scar
                slash = abs((y - 17) - (x - 26) * 0.8) < 0.85
                tuft = ((x - 26) % 4 == 0 and (y - 17) % 4 == 0)
                c = rc("kuro", 1) if slash else rc("maple", 0 if tuft else (3 if x < 32 else 2))
            elif 27 <= y <= 30 and 24 <= x <= 39:
                # Throne velvet seat cushion (3/4 top plane visible!)
                c = rc("red", 3 if y <= 28 and x < 34 else 2)
                if y == 30:
                    c = rc("maple", 1)
            elif 24 <= y <= 33 and (20 <= x <= 24 or 39 <= x <= 43):
                # Heavy clawed obsidian armrests
                if y == 24:
                    c = rc("kawara", 4 if x < 25 else 3)
                elif x in (20, 24, 39, 43):
                    c = rc("kuro", 0)
                else:
                    c = rc("kuro", 3 if x < 24 else 2)
            else:
                # Faceted obsidian frame & curved left horn
                c = rc("kuro", 4 if x < 26 and y < 18 else (3 if x < 31 else 1))
                if y < 15 and x <= 23 - int(round(((13 - min(13, y)) ** 1.25) * 0.22)) + 1:
                    c = rc("kawara", 5)  # sharp sunlit obsidian horn outer bevel
            base.px(x, y, c)

    # Tarnished bronze gem sockets on armrest fronts & cracked emblem on backrest
    base.px(22, 27, rc("red", 4))
    base.px(41, 27, rc("red", 3))
    base.px(29, 20, rc("cha", 4))
    base.px(30, 21, rc("cha", 2))

    # Scatter subtle ancient moss along lower ruins (strictly y >= 33 so static!)
    scatter_moss(base, 5, 34, 19, 44, density=7, seed=551)
    scatter_moss(base, 44, 35, 58, 44, density=7, seed=563)

    # Animate 12 frames: diagonal sunbeam & golden dust motes STRICTLY inside x=16..47, y=0..31!
    motes = [
        (19.0, 2.0, 10.0, 15.0, 0.00),
        (24.0, 1.5, 12.0, 18.0, 0.17),
        (21.0, 8.0, 13.0, 17.0, 0.34),
        (28.0, 4.0, 12.0, 19.0, 0.52),
        (25.0, 12.0, 12.0, 16.0, 0.69),
        (32.0, 9.0, 11.0, 17.0, 0.85),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        pulse = 0.5 + 0.5 * math.sin(phase)

        # Diagonal cathedral sunbeam shaft slanting from broken vault (18..25, y=1) to seat (30..42, y=30)
        for y in range(1, 31):
            beam_cx = 21.0 + y * 0.52 + 0.45 * math.sin(phase)
            half_bw = 4.0 + y * 0.07
            x_lo = max(17, int(math.floor(beam_cx - half_bw)))
            x_hi = min(46, int(math.ceil(beam_cx + half_bw)))
            for x in range(x_lo, x_hi + 1):
                d = abs(x - beam_cx) / half_bw
                cur = cv.get(x, y)
                if cur[3] == 0:
                    # Delicate diagonal sun-ray wisps in open ruin air
                    in_ray_band = (int(round(x - y * 0.52)) % 3 == 0) and d < 0.78
                    if in_ray_band and ((x + y + f // 4) % 3 == 0):
                        cv.px(x, y, rc("yellow", 5 if (d < 0.35 and pulse > 0.5) else 4))
                else:
                    # Soft sunlit pool on obsidian facets & crimson velvet cushion (no solid yellow border)
                    if d < 0.68:
                        if cur == rc("kawara", 5) and (x + y) % 2 == 0:
                            cv.px(x, y, rc("kawara", 6) if pulse < 0.55 else rc("cream", 5))
                        elif cur in (rc("kuro", 3), rc("kuro", 4)) and d < 0.45 and (x + y) % 2 == 0:
                            cv.px(x, y, rc("kawara", 5 if pulse > 0.45 else 4))
                        elif cur in (rc("maple", 2), rc("maple", 3)):
                            cv.px(x, y, rc("red", 3 if pulse > 0.4 else 2))
                        elif cur in (rc("red", 2), rc("red", 3)):
                            cv.px(x, y, rc("orange", 4) if (d < 0.35 and pulse > 0.55) else rc("red", 4))

        # Drifting golden dust motes descending gently through the sunbeam (strictly x=17..46, y=1..30)
        for mx0, my0, mdx, mdy, moff in motes:
            prog = ((f / n_frames) + moff) % 1.0
            mx = int(round(mx0 + mdx * prog + math.sin(prog * 6.28 + mx0) * 0.8))
            my = int(round(my0 + mdy * prog))
            if 17 <= mx <= 46 and 1 <= my <= 30:
                bright = 0.2 < prog < 0.8
                cv.px(
                    mx,
                    my,
                    rc("white", 6) if (bright and (f + int(mx0)) % 3 == 0) else rc("yellow", 5 if bright else 4),
                )

        frames.append(cv)

    return frames


# ==============================================================================
# 4. bd-v6-sundial-century-clock (2x2 = 32x32px, 12 frames)
# ==============================================================================


def build_sundial_century_clock() -> list[Canvas]:
    """Octagonal carved limestone pedestal (`y=16..30`, 100% static) supporting an inclined
    bronze-and-marble astronomical sundial (`y=4..17`), with rotating shadow & golden mote in `y=5..15`.
    """
    w, h, n_frames = 32, 32, 12
    base = Canvas(w, h)

    # Grounded contact shadow beneath octagonal plinth (y=28..30)
    draw_ground_shadow(base, 15.5, 28.5, 11.5, 2.2, outer=rc("pavement", 1), inner=rc("stone", 0))

    # Stepped octagonal carved limestone plinth base (x=5..26, y=25..29)
    for y in range(25, 30):
        inset = 1 if y <= 26 else 0
        x0, x1 = 5 + inset, 26 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 29:
                c = rc("stone", 0)
            elif y == 25:
                c = rc("white", 5 if x < 17 else 4)
            elif y == 27:
                c = rc("stone", 5 if x < 17 else 4)
            else:
                # Octagonal front/chamfer facets
                if x < 10:
                    c = rc("stone", 4)
                elif x <= 21:
                    c = rc("stone", 3 if (x % 5 != 0) else 2)
                else:
                    c = rc("stone", 2)
            base.px(x, y, c)

    # Octagonal fluted limestone pedestal column & bronze collar (x=9..22, y=17..24)
    for y in range(17, 25):
        for x in range(9, 23):
            if x in (9, 22):
                c = rc("stone", 0)
            elif y == 17:
                # Cast-bronze astronomic collar ring
                c = rc("yellow", 4 if x < 16 else 3)
            elif y == 18:
                c = rc("cha", 3 if x < 17 else 1)
            else:
                if x < 13:
                    c = rc("white", 4 if y < 22 else 3)
                elif x <= 18:
                    c = rc("stone", 4 if (x + y) % 3 else 3)
                else:
                    c = rc("stone", 2)
            base.px(x, y, c)

    # Carved golden hourglass / star-glyph relief on front pedestal facet (x=14..17, y=20..23)
    base.hline(14, 17, 20, rc("yellow", 3))
    base.px(15, 21, rc("yellow", 4))
    base.px(16, 22, rc("cha", 4))
    base.hline(14, 17, 23, rc("cha", 3))

    # Creeping century moss & tiny white star-blossom on plinth base (static, y=25..29)
    for mx, my, mc in (
        (6, 28, rc("moss", 2)), (7, 27, rc("moss", 4)), (8, 28, rc("moss", 3)),
        (24, 28, rc("moss", 2)), (23, 27, rc("moss", 3)), (7, 26, rc("white", 6)),
    ):
        base.px(mx, my, mc)

    # Inclined 3/4 bronze-and-marble astronomical sundial plate:
    # Front 3D rim thickness sits at y=15..17; active marble face sits strictly in y=5..15!
    cx, cy = 15.5, 10.0
    # 1) Lower 3D stone & bronze bezel skirt (y=11..17)
    base.ellipse(cx, cy + 1.4, 11.2, 5.8, rc("stone", 0))
    base.ellipse(cx, cy + 0.9, 10.8, 5.4, rc("cha", 2))
    # 2) Upper sunlit cast-bronze rim (y=4..16)
    base.ellipse(cx, cy, 11.0, 5.6, rc("cha", 1))
    base.ellipse(cx, cy, 10.3, 5.1, rc("cha", 4))
    # Top-left sunlit brass rim highlight
    for x in range(6, 22):
        for y in range(4, 11):
            d = ((x - cx) / 10.3) ** 2 + ((y - cy) / 5.1) ** 2
            if 0.74 <= d <= 1.0 and (x + y * 2) < 33:
                base.px(x, y, rc("yellow", 4))

    # 3) Inner marble astronomical dial face (cx=15.5, cy=10.0, rx=8.8, ry=4.3 -> y=6..14!)
    for y in range(5, 16):
        for x in range(6, 26):
            d = ((x - cx) / 8.9) ** 2 + ((y - cy) / 4.35) ** 2
            if d <= 1.0:
                if d > 0.82:
                    c = rc("cream", 4 if x < 16 else 3)
                else:
                    c = rc("white", 6 if (x < 16 and y < 11) else (5 if x < 19 else 4))
                base.px(x, y, c)

    # 12 engraved gold hour ticks around inner marble rim (strictly y=6..14)
    tick_coords: list[tuple[int, int, float]] = []
    for h_i in range(12):
        ang = -math.pi / 2.0 + 2.0 * math.pi * (h_i / 12.0)
        tx = int(round(cx + math.cos(ang) * 7.8))
        ty = int(round(cy + math.sin(ang) * 3.7))
        ty = max(6, min(14, ty))
        tick_coords.append((tx, ty, ang))
        base.px(tx, ty, rc("yellow", 3 if h_i % 3 == 0 else 2))

    def _draw_gnomon(cv: Canvas) -> None:
        """Draw crisp triangular brass gnomon standing at dial center (x=14..17, y=5..10)."""
        cv.vline(15, 5, 10, rc("yellow", 5))
        cv.vline(16, 6, 10, rc("cha", 3))
        cv.line(13, 10, 15, 6, rc("yellow", 4))
        cv.px(14, 9, rc("yellow", 3))
        cv.px(14, 10, rc("cha", 4))
        cv.px(17, 10, rc("cha", 1))
        cv.px(15, 5, rc("white", 6))

    _draw_gnomon(base)

    # Animate 12 frames: cast shadow + golden constellation time-mote strictly in y=5..15!
    # Bottom cells (0,1),(1,1) [y=16..31] remain 100% byte-identical!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        tx, ty, ang = tick_coords[f]

        # Cast shadow ray opposite the golden sun-mote (sweeping smoothly across 12 hours)
        sh_ang = ang + math.pi
        for step in range(1, 9):
            r_frac = step / 8.0
            sx = int(round(cx + math.cos(sh_ang) * 7.5 * r_frac))
            sy = int(round(cy + math.sin(sh_ang) * 3.6 * r_frac))
            if 6 <= sx <= 25 and 6 <= sy <= 14:
                cv.px(sx, sy, rc("coolwhite", 1 if step <= 4 else 2))
                if step <= 5 and 6 <= sy + 1 <= 14:
                    cv.px(sx, sy + 1, rc("white", 2))

        # Re-stamp gnomon cleanly above cast shadow
        _draw_gnomon(cv)

        # Illuminated current hour tick & orbiting golden century mote (strictly y=5..15!)
        cv.px(tx, ty, rc("yellow", 5))
        prev_tx, prev_ty, _ = tick_coords[(f - 1) % 12]
        cv.px(prev_tx, prev_ty, rc("yellow", 4))

        mote_x = int(round(cx + math.cos(ang) * 8.4))
        mote_y = max(5, min(15, int(round(cy + math.sin(ang) * 4.0)) - 1))
        cv.px(mote_x, mote_y, rc("white", 6))
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = mote_x + dx, mote_y + dy
            if 5 <= nx <= 26 and 5 <= ny <= 15:
                cv.px(nx, ny, rc("yellow", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 5. bd-v6-bld-old-priest-cottage (5x5 = 80x80px, 8 frames, DOOR AT (2,4))
# ==============================================================================


def build_old_priest_cottage() -> list[Canvas]:
    """Woodland retired priest's log-and-stone cottage (`80x80`px, `8`f):
    - Mossy split-cedar shingle 3/4 roof & front gable, stone chimney on right (`x=62..73, y=9..42`)
      puffing 8f hearth smoke strictly inside top-right cell `(4,0)` (`x=64..79, y=0..15`).
    - Arched wooden door at `(2,4)` (`x=34..45, y=57..77`) with carved star-cross emblem (no text).
    - Warm study window (`x=12..25, y=48..60`) flickering strictly inside `(1,3)` (`x=16..31, y=48..63`).
    - 23/25 cells 100% static!
    """
    w, h, n_frames = 80, 80, 8
    base = Canvas(w, h)

    # Grounded foundation contact shadow (y=75..78)
    draw_ground_shadow(base, 40.0, 76.0, 35.5, 2.8, outer=rc("pavement", 1), inner=rc("wood", 0))

    # 1. River-stone foundation plinth (x=7..72, y=69..76)
    fill_ashlar(base, 7, 69, 72, 76, ramp="stone", base=3, course_h=4, block_w=7, seed=701)
    scatter_moss(base, 7, 71, 72, 76, density=5, seed=709)

    # 2. Whitewashed lime-plaster & notched-log walls (x=8..71, y=44..69)
    for y in range(44, 70):
        for x in range(8, 72):
            if x in (8, 71):
                c = rc("wood", 0)
            elif x <= 11 or x >= 68:
                # Corner horizontal stacked round log quoins
                log_row = (y - 44) % 4
                if log_row == 0:
                    c = rc("wood", 1)
                elif log_row == 1:
                    c = rc("cedar", 4 if x < 40 else 3)
                else:
                    c = rc("wood", 3 if x < 40 else 2)
            elif x in (28, 29, 50, 51):
                # Vertical hand-hewn timber posts framing central entrance bay
                c = rc("wood", 1 if x in (29, 51) else 3)
            elif y in (44, 45):
                # Deep eaves shadow under roof overhang
                c = rc("wood", 1 if y == 44 else 2)
            elif y in (61, 62) and (x < 28 or x > 51):
                # Horizontal timber waist beam
                c = rc("wood", 3 if y == 61 else 1)
            else:
                # Warm whitewashed woodland plaster with subtle trowel grain
                gh = hash2d(x // 2, y // 2, 719)
                shade = 5 if x < 48 else 4
                if (gh % 7) == 0:
                    shade -= 1
                elif (gh % 11) == 0 and x < 50:
                    shade += 1
                c = rc("cream", shade)
            base.px(x, y, c)

    # Projecting notched log end-grain medallions on left & right corners (x=5..8 and x=71..74)
    for ly in range(47, 68, 4):
        for lx_c, is_left in ((6, True), (73, False)):
            base.rect(lx_c - 1, ly, lx_c + 1, ly + 2, rc("wood", 0))
            base.px(lx_c, ly + 1, rc("cedar", 5 if is_left else 4))
            base.px(lx_c + (1 if is_left else -1), ly + 1, rc("cedar", 3))

    # 3. Main 3/4 mossy split-cedar shingle roof (y=15..44, x=3..76)
    for y in range(15, 45):
        t = (y - 15) / 29.0
        rx0 = int(round(12 - t * 9))
        rx1 = int(round(67 + t * 9))
        course = (y - 15) // 4
        ry = (y - 15) % 4
        stagger = (course % 2) * 3
        for x in range(rx0, rx1 + 1):
            if y == 15:
                # Carved ridge log beam
                c = rc("wood", 0 if x in (rx0, rx1) else 2)
            elif y == 16:
                c = rc("cedar", 5 if x < 45 else 4)
            elif y == 44 or x in (rx0, rx1):
                c = rc("wood", 0)
            elif y == 43:
                c = rc("cedar", 2 if x > 45 else 3)
            else:
                sh_i = (x + stagger) // 5
                sh_rem = (x + stagger) % 5
                sh_h = hash2d(sh_i, course, 733)
                base_idx = 4 if x < 38 else (3 if x < 56 else 2)
                if ry == 3 or sh_rem == 0:
                    idx = base_idx - 2
                elif ry == 0:
                    idx = base_idx + 1
                else:
                    idx = base_idx + ((sh_h % 3) - 1)
                c = rc("cedar" if (sh_h % 2 == 0) else "wood", max(1, idx))
            base.px(x, y, c)

    # 4. Stone chimney on right roof/wall (x=62..73, y=9..42)
    fill_ashlar(base, 62, 12, 73, 42, ramp="stone", base=4, course_h=4, block_w=6, seed=743)
    # Stepped chimney cap at y=9..12 (sits cleanly inside top of (3,0)/(4,0), static!)
    fill_stone_top(base, 61, 9, 74, 12, ramp="stone", base=5, slab_w=5, slab_h=3, seed=751)
    base.rect(65, 9, 70, 10, rc("kuro", 0))  # Dark flue mouth at (65..70, 9..10) -> inside x>=65!
    scatter_moss(base, 62, 22, 73, 41, density=5, seed=757)

    # 5. Central steep front gable over entrance bay (x=21..58, y=17..44)
    for y in range(17, 45):
        half_g = int(round((y - 17) * 18.5 / 27.0))
        gx0, gx1 = 39 - half_g, 40 + half_g
        for x in range(gx0 - 2, gx1 + 3):
            if x < gx0 or x > gx1:
                # Heavy cedar bargeboard rafters + drop shadow
                c = rc("wood", 0 if x in (gx0 - 2, gx1 + 2) else (4 if x < 40 else 2))
            elif y >= 42:
                # Horizontal gable tie-beam
                c = rc("wood", 1 if y == 44 else (4 if y == 42 else 2))
            else:
                # Sunlit cream gable plaster + diagonal timber braces
                brace = abs(abs(x - 39.5) - (41 - y) * 0.45) < 0.9 and y > 28
                if brace:
                    c = rc("wood", 2)
                else:
                    c = rc("cream", 5 if x < 41 else 4)
            base.px(x, y, c)
    # Carved wooden spire finial at gable apex (x=39..40, y=13..17)
    base.vline(39, 13, 17, rc("cedar", 5))
    base.vline(40, 14, 17, rc("wood", 2))

    # Round leaded attic window in gable (cx=39.5, cy=31.0, r=5.2)
    base.disc(39.5, 31.0, 5.4, rc("stone", 1))
    base.disc(39.5, 31.0, 4.4, rc("stone", 4))
    base.disc(39.5, 31.0, 3.3, rc("glass", 3))
    base.px(38, 29, rc("glass", 6))
    base.px(38, 30, rc("glass", 5))
    base.hline(36, 43, 31, rc("wood", 1))
    base.vline(39, 28, 34, rc("wood", 1))

    # Lush woodland moss & fern clusters across roof slopes (static)
    draw_foliage_cluster(base, 14, 24, 5, ramp="moss", seed=761)
    draw_foliage_cluster(base, 11, 33, 5, ramp="foliage", seed=769)
    draw_foliage_cluster(base, 21, 29, 4, ramp="moss", seed=773)
    draw_foliage_cluster(base, 56, 24, 4, ramp="moss", seed=787)
    scatter_moss(base, 6, 35, 24, 42, density=4, seed=797)

    # 6. Arched wooden door at (2,4) = x=32..47, y=64..79 (door x=34..45, y=57..76 + step)
    # Stone arch surround (x=32..47, y=54..76)
    for y in range(54, 77):
        for x in range(32, 48):
            dx = (x - 39.5) / 8.0
            dy = (y - 61.0) / 7.5
            if y < 61 and (dx * dx + dy * dy) > 1.05:
                continue
            in_door = (34 <= x <= 45) and (
                y >= 61 or (((x - 39.5) / 6.0) ** 2 + ((y - 61.0) / 5.2) ** 2 <= 1.0)
            )
            if in_door:
                # Vertical seasoned oak door planks
                plank_sep = (x - 34) % 3 == 0 and x > 34
                c = rc("wood", 1 if plank_sep or y == 76 else (4 if x < 40 else 3))
                base.px(x, y, c)
            else:
                # Dressed stone arch voussoirs
                joint = ((x + y) % 4 == 0)
                base.px(x, y, rc("stone", 2 if joint else (5 if x < 40 else 4)))

    # Wrought-iron hinges & brass ring handle on door
    base.hline(34, 38, 63, rc("steel", 2))
    base.hline(34, 38, 71, rc("steel", 2))
    base.px(43, 67, rc("yellow", 5))
    base.px(43, 68, rc("cha", 4))
    # Wide welcoming flagstone doorstep at (2,4) bottom (x=32..47, y=76..78)
    fill_stone_top(base, 32, 76, 47, 78, ramp="stone", base=5, slab_w=5, slab_h=2, seed=809)

    # Carved sacred golden star-cross emblem (NO text!) on stone medallion above arch (x=36..43, y=46..53)
    # plus engraved oak star-cross relief directly on upper door panel (x=38..41, y=59..62)
    base.disc(39.5, 49.5, 3.6, rc("stone", 2))
    base.disc(39.5, 49.5, 2.8, rc("stone", 5))
    base.vline(39, 46, 53, rc("yellow", 5))
    base.vline(40, 47, 52, rc("cha", 4))
    base.hline(36, 43, 49, rc("yellow", 5))
    base.hline(37, 42, 50, rc("cha", 4))
    base.px(39, 49, rc("white", 6))
    # Carved star-cross emblem on upper oak door panel
    base.vline(39, 59, 63, rc("yellow", 4))
    base.hline(37, 41, 61, rc("yellow", 4))
    base.px(39, 61, rc("yellow", 5))
    # Subtle brass porch lantern at (29..31, 58..63) (static!)
    base.rect(29, 59, 31, 62, rc("cha", 2))
    base.px(30, 60, rc("yellow", 5))
    base.px(30, 61, rc("orange", 4))

    # 7. Left study window (frame x=12..25, y=48..60; glass x=14..23, y=49..58)
    base.rect(12, 48, 25, 59, rc("wood", 1))
    # Wooden shutters at x=12..13 and x=24..25
    fill_wood_planks(base, 12, 48, 13, 59, ramp="cedar", base=3, plank_size=3, seed=821)
    fill_wood_planks(base, 24, 48, 25, 59, ramp="cedar", base=3, plank_size=3, seed=823)
    # Warm golden study interior glow (x=14..15 stays static; x=16..23 flickers in (1,3)!)
    for y in range(49, 59):
        for x in range(14, 24):
            if x == 18 or y == 53:
                c = rc("wood", 1)  # Mullion crossbars
            elif x < 16:
                c = rc("orange", 3 if y > 53 else 4)  # Static left pane edge in cell (0,3)!
            else:
                c = rc("yellow", 4 if y > 53 else 3)
            base.px(x, y, c)
    fill_stone_top(base, 11, 59, 26, 61, ramp="stone", base=5, slab_w=5, slab_h=2, seed=827)

    # Stacked split firewood & chopping log under left window (x=10..26, y=65..75, static)
    for ly in range(69, 75, 2):
        for lx in range(11, 23, 3):
            base.rect(lx, ly, lx + 2, ly + 1, rc("wood", 1))
            base.px(lx + 1, ly, rc("cedar", 5))
    base.hline(10, 23, 68, rc("cedar", 3))

    # 8. Right window (x=53..66, y=48..58, static) + vegetable & herb garden box (x=50..69, y=62..75)
    base.rect(53, 48, 66, 58, rc("wood", 1))
    for y in range(49, 58):
        for x in range(55, 65):
            if x == 59 or y == 53:
                c = rc("wood", 1)
            else:
                c = rc("orange", 4 if (x < 59 and y > 53) else 3)
            base.px(x, y, c)
    base.px(57, 55, rc("yellow", 5))
    fill_stone_top(base, 52, 58, 67, 60, ramp="stone", base=5, slab_w=5, slab_h=2, seed=829)

    # Cedar raised vegetable & medicinal herb planter box (x=50..69, y=65..75)
    fill_wood_planks(base, 50, 67, 69, 75, ramp="cedar", base=3, plank_size=3, seed=839)
    base.rect(51, 65, 68, 67, rc("soil", 2))
    # Lush cabbages, leafy herbs, carrots/tomatoes & blue medicinal blossoms
    for hx, hy, hr, hramp in (
        (54, 64, 3, "foliage"), (60, 64, 3, "green"), (65, 64, 3, "foliage"),
    ):
        draw_foliage_cluster(base, hx, hy, hr, ramp=hramp, seed=hx + 800)
    for vx, vy, vc in (
        (53, 63, rc("glass", 6)), (55, 65, rc("glass", 5)),
        (59, 63, rc("red", 4)), (61, 65, rc("orange", 4)),
        (65, 63, rc("yellow", 5)), (67, 64, rc("glass", 6)),
    ):
        base.px(vx, vy, vc)

    # Animate 8 frames: ONLY cell (4,0) [x=64..79, y=0..15] and cell (1,3) [x=16..31, y=48..63]!
    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # (A) Detached curly hearth smoke puffs strictly inside cell (4,0): x=65..78, y=1..8
        for p_i, base_off in ((0, 0.0), (1, 0.48)):
            prog = ((f / n_frames) + base_off) % 1.0
            sx = 68.0 + prog * 5.2 + math.sin(prog * 6.28 + p_i * 1.7) * 1.1
            sy = 7.8 - prog * 5.8
            rad = 1.4 + prog * 0.9 if prog < 0.65 else 2.0 * (1.0 - (prog - 0.65) / 0.35)
            if rad >= 0.75:
                c_hi = rc("white", 6 if prog < 0.35 else 5)
                c_mid = rc("white", 4)
                c_lo = rc("coolwhite", 3 if prog < 0.5 else 2)
                for py in range(max(1, int(sy - 3)), min(8, int(sy + 3)) + 1):
                    for px_s in range(max(65, int(sx - 3)), min(78, int(sx + 3)) + 1):
                        d2 = (px_s - sx) ** 2 + (py - sy) ** 2
                        if d2 <= rad * rad:
                            if px_s <= sx and py <= sy:
                                cv.px(px_s, py, c_hi)
                            elif py <= sy + 0.5:
                                cv.px(px_s, py, c_mid)
                            else:
                                cv.px(px_s, py, c_lo)

        # (B) Subtle warm candle study flicker strictly inside cell (1,3): x=16..23, y=49..58
        sway = int(round(math.sin(phase) * 0.8))
        bright = math.cos(phase) > -0.2
        candle_x = max(19, min(22, 20 + sway))
        for y in range(49, 59):
            if y == 53:
                continue
            for x in range(16, 24):
                if x == 18:
                    continue
                d = math.hypot(x - candle_x, (y - 56.0) * 0.9)
                if d < 1.5:
                    cv.px(x, y, rc("white", 6) if bright else rc("yellow", 5))
                elif d < 3.4:
                    cv.px(x, y, rc("yellow", 5 if bright else 4))
                elif d < 5.5:
                    cv.px(x, y, rc("yellow", 4) if bright else rc("orange", 4))
                else:
                    cv.px(x, y, rc("orange", 4 if y > 53 else 3))
        # Tiny candle wax stub at y=57..58
        cv.px(20, 58, rc("cream", 5))

        frames.append(cv)

    return frames


# ==============================================================================
# 6. bd-v6-coastal-sunrise-bell (2x3 = 32x48px, 8 frames)
# ==============================================================================


def build_coastal_sunrise_bell() -> list[Canvas]:
    """Seaside stone-and-timber belfry pavilion (`32x48`px, `8`f):
    - Pitched coastal slate canopy (`y=3..15`, static) & weathered stone platform (`y=30..46`, static).
    - Heavy cast-bronze temple bell (`y=15..27`) pivoting from fixed crown at `y=15` so all
      1px bell sway & warm golden-peach sunrise catchlights stay strictly inside `y=16..30`!
    """
    w, h, n_frames = 32, 48, 8
    base = Canvas(w, h)

    # Grounded shadow under seaside stone platform (y=44..46)
    draw_ground_shadow(base, 15.5, 44.8, 14.2, 2.2, outer=rc("pavement", 1), inner=rc("stone", 0))

    # Static seaside dressed-granite & mossy cobblestone base (x=2..29, y=30..45)
    fill_stone_top(base, 3, 30, 28, 34, ramp="stone", base=5, slab_w=6, slab_h=3, seed=907)
    fill_ashlar(base, 2, 34, 29, 45, ramp="stone", base=3, course_h=4, block_w=6, seed=911)
    # Front stone stair steps (x=10..21, y=36..45)
    for s_i, sy in enumerate((36, 39, 42)):
        fill_stone_top(base, 10, sy, 21, sy + 2, ramp="white", base=4, slab_w=5, slab_h=2, seed=919 + s_i)
    scatter_moss(base, 3, 38, 9, 44, density=4, seed=929)
    scatter_moss(base, 22, 38, 28, 44, density=4, seed=937)

    # Timber belfry posts (left x=4..7, right x=24..27, y=13..31) with stone pier bases
    for px0, is_east in ((4, False), (24, True)):
        fill_wood_planks(base, px0, 13, px0 + 3, 31, ramp="wood", base=3 if not is_east else 4, vertical=True, plank_size=2, seed=941 + px0)
        # Warm eastern sunrise rim glint along right-facing edges of timber posts (static)
        base.vline(px0 + 2, 16, 29, rc("orange", 4 if is_east else 3))
        # Carved stone post plinths mortised cleanly onto stone deck (y=30..33)
        fill_ashlar(base, px0 - 1, 30, px0 + 4, 33, ramp="stone", base=4, course_h=3, block_w=5, seed=953 + px0)
    # Continuous front cornice lip across stone pavilion deck (y=33..34)
    base.hline(3, 28, 33, rc("white", 4))
    base.hline(2, 29, 34, rc("stone", 1))

    # Heavy cedar crossbeam & diagonal wind-braces under eaves (y=12..17)
    fill_wood_planks(base, 4, 12, 27, 14, ramp="wood", base=3, plank_size=2, seed=967)
    base.line(7, 17, 10, 14, rc("wood", 2))
    base.line(24, 17, 21, 14, rc("wood", 3))
    # Fixed iron/bronze bell suspension shackle at y=14..15 (static pivot!)
    base.rect(14, 14, 17, 15, rc("cha", 2))
    base.px(15, 14, rc("yellow", 4))
    base.px(16, 15, rc("cha", 4))

    # Pitched coastal slate canopy roof (x=1..30, y=3..13, 100% static in top row!)
    for y in range(4, 14):
        half_r = 5 + int(round((y - 4) * 9.8 / 9.0))
        rx0 = max(1, 15 - half_r)
        rx1 = min(30, 16 + half_r)
        ry = (y - 4) % 3
        for x in range(rx0, rx1 + 1):
            if y == 4:
                c = rc("kawara", 5 if x < 20 else 6)
            elif y == 13 or x in (rx0, rx1):
                c = rc("kawara", 0)
            elif y == 12:
                # Warm golden-peach sunrise catchlight on eastern eaves lip
                c = rc("orange", 4) if x > 18 else rc("kawara", 4)
            else:
                joint = ((x + (y // 3) * 2) % 4 == 0)
                if joint or ry == 2:
                    c = rc("kawara", 2)
                else:
                    # Eastern/right slope catches warm morning sun, left is cool slate
                    c = rc("kawara", 5 if x >= 16 else 4)
                    if x >= 21 and ry == 0:
                        c = rc("orange", 4)
            base.px(x, y, c)
    # Bronze roof spire finial at apex (x=15..16, y=2..4)
    base.vline(15, 2, 4, rc("yellow", 4))
    base.vline(16, 3, 4, rc("orange", 4))
    base.px(15, 2, rc("yellow", 5))

    # Sway offsets across 8 frames: smooth pendulum (-1, -1, 0, +1, +1, +1, 0, -1) with sub-pixel rim shift
    sway_table = [
        (-1.0, 0.25),
        (-0.6, 0.45),
        (0.0, 0.70),
        (0.6, 0.92),
        (1.0, 1.00),
        (0.6, 0.85),
        (0.0, 0.55),
        (-0.6, 0.30),
    ]

    frames: list[Canvas] = []
    for f in range(n_frames):
        cv = base.clone()
        sway_f, sun_glow = sway_table[f]

        # Sculpt heavy cast-bronze coastal temple bell strictly in y=16..28 (middle cells (0,1),(1,1)!)
        for y in range(16, 28):
            t = (y - 16) / 11.0  # 0 at top shoulder -> 1 at flared sound-bow rim
            shift = int(round(sway_f * (0.25 + 0.75 * t)))
            if y == 16:
                half_w = 3
            elif y <= 18:
                half_w = 4
            elif y <= 24:
                half_w = 5
            elif y == 25:
                half_w = 6
            else:
                half_w = 6

            cx_b = 15.5 + shift
            bx0 = int(round(cx_b - half_w))
            bx1 = int(round(cx_b + half_w - 1))

            for x in range(bx0, bx1 + 1):
                rel = (x - bx0) / max(1.0, bx1 - bx0)  # 0=west/left -> 1=east/sunrise right
                if x == bx0 or (y == 27 and x in (bx0, bx1)):
                    c = rc("cha", 0)
                elif x == bx1:
                    # Warm golden-peach eastern sunrise rim catchlight!
                    c = rc("yellow", 5) if (sun_glow > 0.65 and 18 <= y <= 25) else rc("orange", 4)
                elif y in (19, 24):
                    # Raised horizontal liturgical bands with sea-salt verdigris patina
                    if rel > 0.72:
                        c = rc("yellow", 5 if sun_glow > 0.5 else 4)
                    elif 0.25 <= rel <= 0.55:
                        c = rc("midori", 3 if y == 19 else 4)
                    else:
                        c = rc("cha", 3)
                elif y == 27:
                    # Thick flared sound-bow lip
                    c = rc("yellow", 4 if rel > 0.6 else 3) if rel > 0.35 else rc("cha", 2)
                else:
                    # Cast-bronze body with patina & warm sunrise specular band
                    if rel > 0.74:
                        c = rc("orange", 5 if sun_glow > 0.7 else 4)
                    elif rel > 0.52:
                        c = rc("yellow", 4 if sun_glow > 0.55 else 3)
                    elif rel > 0.28:
                        if (x + y) % 5 == 0:
                            c = rc("midori", 3)
                        else:
                            c = rc("cha", 4)
                    else:
                        c = rc("cha", 2 if rel > 0.12 else 1)
                cv.px(x, y, c)

        # Swinging bronze clapper & wooden striker beam hint below bell mouth (y=28..29, strictly <= 30!)
        clap_x = int(round(15.5 + sway_f * 1.35))
        cv.px(clap_x, 28, rc("yellow", 4 if sun_glow > 0.6 else 3))
        cv.px(clap_x + 1, 28, rc("orange", 4))
        cv.px(clap_x, 29, rc("cha", 1))

        # Subtle sunrise sparkle glint on bell shoulder when swung toward eastern sun (strictly y=18..26)
        if f in (3, 4, 5):
            gx = int(round(19 + sway_f))
            gy = 20 if f != 4 else 21
            draw_sparkle(cv, gx, gy, 2 if f == 4 else 1, core=rc("white", 6), arm=rc("yellow", 5))

        frames.append(cv)

    return frames


# ==============================================================================
# Batch Entry Point
# ==============================================================================


def build_all() -> None:
    builders = [
        ("bd-v6-meteor-viewing-hill", build_meteor_viewing_hill),
        ("bd-v6-triumphal-flower-arch", build_triumphal_flower_arch),
        ("bd-v6-demon-lord-broken-throne", build_demon_lord_broken_throne),
        ("bd-v6-sundial-century-clock", build_sundial_century_clock),
        ("bd-v6-bld-old-priest-cottage", build_old_priest_cottage),
        ("bd-v6-coastal-sunrise-bell", build_coastal_sunrise_bell),
    ]
    for kit_id, fn in builders:
        frames = fn()
        save_png_kit(kit_id, frames, rep_frame=2)
        sc, tc = _count_static_cells(frames)
        print(f"          └─ static cells: {sc}/{tc} ({tc - sc} animated)")


if __name__ == "__main__":
    build_all()
