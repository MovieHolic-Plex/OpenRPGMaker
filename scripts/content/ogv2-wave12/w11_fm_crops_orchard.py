#!/usr/bin/env python3
"""Worker W11 — Farm Valley Crops, Orchard Trees & Ranch Fences (14 pieces).

Produces 14 strict 3/4 pixel-art sprites locked to `fable-city.json` (`pv=0`, `av=0`, `no-pure-black`)
and publishes via `_pal.verify_and_publish("w11", "farm-valley", ...)` + `/tmp/preview_w11.png` (3x).
"""
from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw

from _pal import Canvas, c, verify_and_publish


# ---------------------------------------------------------------------------
# Shared micro-helpers for sculpted organic beds, leaf tufts, and wood grain
# ---------------------------------------------------------------------------

def draw_tilled_bed(cv: Canvas, x0: int, y0: int, x1: int, y1: int, furrows: tuple[int, ...] = ()) -> None:
    """3/4 raised garden soil mound with chamfered corners, top plane, front bevel & shadow."""
    # Contact shadow bottom-right
    for y in range(y0 + 3, y1 + 2):
        for x in range(x0 + 2, x1 + 2):
            dx = max(0, x0 + 4 - x, x - (x1 - 3))
            dy = max(0, y0 + 5 - y, y - (y1 - 2))
            if dx + dy <= 3:
                cv.px(x, y, c("asphalt", 0))

    # Main mound body
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(0, x0 + 2 - x, x - (x1 - 3))
            dy = max(0, y0 + 2 - y, y - (y1 - 3))
            if dx + dy > 2:
                continue
            on_edge = (
                x == x0 or x == x1 - 1 or y == y0 or y == y1 - 1 or dx + dy == 2
            )
            if on_edge:
                cv.px(x, y, c("soil", 0) if y >= y1 - 2 or x >= x1 - 2 else c("soil", 1))
            elif y >= y1 - 3:
                # Front sloped bank of raised bed
                sh = 1 if (x + y) % 3 == 0 else 2
                cv.px(x, y, c("soil", sh))
            elif y <= y0 + 1:
                # Top sunlit lip
                cv.px(x, y, c("soil", 4 if (x % 4 != 0) else 3))
            else:
                # Tilled loam texture (2-3px clods)
                h = ((x // 2) * 7 + (y // 2) * 13) % 7
                idx = 4 if h == 0 else (2 if h in (1, 2) else 3)
                cv.px(x, y, c("soil", idx))

    # Horizontal plowed furrow grooves
    for fy in furrows:
        for x in range(x0 + 3, x1 - 3):
            cv.px(x, fy, c("soil", 1))
            if fy + 1 < y1 - 2 and x % 3 != 0:
                cv.px(x, fy + 1, c("soil", 4))


def draw_leaf_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    ramp: str = "foliage",
    seed: int = 1,
    bright_top: bool = True,
) -> None:
    """Irregular scalloped leaf tuft (never a smooth gradient ball)."""
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            ang = ((dx * 5 + dy * 9 + seed * 3) % 5) * 0.09
            nd = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if nd > 1.05 - ang:
                continue
            px_x, px_y = cx + dx, cy + dy
            if nd > 0.78 - ang * 0.5:
                # Soft leaf-edge contour: lighter on upper-left, dark recess on lower-right
                edge_i = 2 if (dx + dy < 0 and bright_top) else 1
                if dx > rx // 2 and dy > 0:
                    edge_i = 0
                cv.px(px_x, px_y, c(ramp, edge_i))
            else:
                # Clustered 2x2 leaf pockets
                pocket = ((px_x // 2) * 5 + (px_y // 2) * 11 + seed) % 6
                if dx + dy < -rx * 0.25 and bright_top:
                    ci = 6 if pocket == 0 else (5 if pocket < 4 else 4)
                elif dx + dy < ry * 0.2:
                    ci = 5 if pocket == 0 else (4 if pocket < 4 else 3)
                else:
                    ci = 3 if pocket < 2 else (2 if pocket < 5 else 1)
                cv.px(px_x, px_y, c(ramp, ci))


# ---------------------------------------------------------------------------
# 1. fm-crop-golden-wheat (organic, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_golden_wheat() -> Canvas:
    cv = Canvas(3, 2)
    draw_tilled_bed(cv, 2, 18, 46, 30, furrows=(23,))

    # 3 staggered rows of dense golden wheat sheaves (back -> mid -> front)
    rows = [
        (4, 17, 11),   # back row: y_top_base, y_root, count
        (7, 22, 12),   # mid row
        (11, 27, 11),  # front row
    ]
    for r_idx, (y_ear, y_root, cnt) in enumerate(rows):
        for i in range(cnt):
            bx = 5 + int(i * 38 / max(1, cnt - 1)) + ((r_idx + i) % 2 - 1)
            lean = 1 if (i + r_idx) % 3 != 0 else -1
            # Draw 3 bundled stalks per tuft
            for s in (-1, 0, 1):
                sx0 = bx + s
                for sy in range(y_ear + 4, y_root + 1):
                    t = (sy - (y_ear + 4)) / max(1, y_root - (y_ear + 4))
                    sx = sx0 - int((1.0 - t) * lean)
                    if sy >= y_root - 1:
                        col = c("straw", 1)
                    elif s == -1:
                        col = c("straw", 3 if r_idx == 2 else 2)
                    elif s == 1:
                        col = c("straw", 1 if (sy % 3 == 0) else 2)
                    else:
                        col = c("yellow", 2 if sy % 2 == 0 else 3)
                    cv.px(sx, sy, col)

            # Plump drooping golden grain ear at top (shows 3/4 canopy of golden heads)
            ex = bx + lean
            ey = y_ear + ((i * 3 + r_idx) % 2)
            # Dark warm contour around right/bottom of ear so each wheat head separates cleanly
            cv.px(ex, ey + 5, c("straw", 1))
            cv.px(ex + lean, ey + 4, c("yellow", 1))
            cv.vline(ex + 2, ey + 1, ey + 5, c("straw", 1 if r_idx < 2 else 2))
            # Segmented kernels (2x5 plump wheat head)
            for k in range(5):
                ky = ey + k
                kx = ex + (lean if k < 2 else 0)
                cv.px(kx - 1, ky, c("yellow", 5 if (k < 2 and i % 2 == 0) else 4))
                cv.px(kx, ky, c("yellow", 4 if k < 2 else 3))
                cv.px(kx + 1, ky, c("yellow", 2 if k >= 2 else 3))
            # Fine golden awn whiskers at tip
            cv.px(ex + lean, ey - 1, c("straw", 5))
            cv.px(ex + lean * 2, ey, c("yellow", 4))
            if i % 2 == 0:
                cv.px(ex - 1, ey - 1, c("straw", 4))

    # Crisp dark warm separation crevices between front sheaves so clusters read clearly
    for x in range(6, 43, 4):
        cv.px(x, 21 + (x % 2), c("straw", 0))
        cv.px(x + 1, 25, c("soil", 1))
    return cv


# ---------------------------------------------------------------------------
# 2. fm-crop-pumpkin-patch (organic, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_pumpkin(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Plump ribbed 3/4 orange pumpkin with concave top stem & bottom shadow."""
    # Contact shadow
    cv.ellipse_fill(cx + 1, cy + ry, rx, max(2, ry // 2), c("soil", 0))
    # Outer ribbed pumpkin body
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            # Scalloped top/bottom silhouette along vertical ribs
            rib_mod = 0.08 if abs(dx) in (0, max(2, rx // 2)) else 0.0
            nd = (dx / max(1.0, rx)) ** 2 + (dy / max(1.0, ry)) ** 2
            if nd > 1.04 + rib_mod:
                continue
            px_x, px_y = cx + dx, cy + dy
            if nd > 0.80 + rib_mod:
                # Material-colored contour
                cv.px(px_x, px_y, c("orange", 0) if (dy > 0 or dx > 1) else c("orange", 1))
            else:
                is_groove = (rx >= 5 and dx in (-rx // 2, 0, rx // 2) and dy > -ry + 1)
                if is_groove:
                    cv.px(px_x, px_y, c("orange", 2 if dy < 0 else 1))
                elif dy <= -ry // 2 and dx <= 1:
                    cv.px(px_x, px_y, c("orange", 5 if dx < 0 else 4))
                elif dy < ry // 3 and dx < rx // 2:
                    cv.px(px_x, px_y, c("orange", 4 if dx <= 0 else 3))
                else:
                    cv.px(px_x, px_y, c("orange", 2 if dy < ry - 1 else 1))

    # 3/4 top stem hollow + curly woody-green stem
    cv.px(cx, cy - ry + 1, c("orange", 1))
    cv.px(cx - 1, cy - ry + 1, c("orange", 2))
    cv.px(cx, cy - ry, c("moss", 2))
    cv.px(cx, cy - ry - 1, c("moss", 3))
    cv.px(cx + 1, cy - ry - 2, c("foliage", 4))
    cv.px(cx + 2, cy - ry - 1, c("moss", 2))


def make_pumpkin_patch() -> Canvas:
    cv = Canvas(3, 2)
    draw_tilled_bed(cv, 2, 6, 46, 30, furrows=(14, 23))

    # Winding green pumpkin vines across soil
    vine_pts = [
        (6, 12), (10, 11), (15, 12), (20, 14), (25, 13), (30, 12), (36, 14), (41, 16),
        (8, 22), (14, 21), (21, 20), (27, 21), (33, 22), (40, 24),
    ]
    for vx, vy in vine_pts:
        cv.rect(vx, vy, vx + 3, vy + 2, c("foliage", 2))
        cv.px(vx, vy, c("foliage", 4))

    # Broad lobed pumpkin leaves scattered around vines
    leaf_spots = [
        (7, 10, 4, 3), (19, 9, 4, 3), (39, 10, 4, 3),
        (6, 22, 4, 3), (24, 16, 4, 3), (42, 20, 4, 3),
        (16, 26, 3, 2), (27, 26, 3, 2),
    ]
    for lx, ly, lrx, lry in leaf_spots:
        draw_leaf_cluster(cv, lx, ly, lrx, lry, "foliage", seed=lx + ly)
        # Bright leaf midrib vein
        cv.px(lx - 1, ly, c("foliage", 6))
        cv.px(lx, ly, c("foliage", 5))

    # 4 plump ribbed orange pumpkins (back-to-front painter's order)
    draw_pumpkin(cv, 29, 11, 5, 4)   # back-right medium
    draw_pumpkin(cv, 13, 16, 6, 5)   # left hero large
    draw_pumpkin(cv, 22, 22, 4, 3)   # center-front small
    draw_pumpkin(cv, 34, 21, 6, 5)   # right-front large

    # Small curly vine tendrils
    for tx, ty in ((5, 16), (42, 14), (19, 27)):
        cv.px(tx, ty, c("foliage", 5))
        cv.px(tx + 1, ty - 1, c("foliage", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. fm-crop-tomato-trellis (organic, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_tomato_trellis() -> Canvas:
    cv = Canvas(3, 2)
    draw_tilled_bed(cv, 2, 18, 46, 30, furrows=(24,))

    # Wooden trellis frame: 4 vertical cedar stakes + 2 horizontal bamboo crossbars
    stakes = (6, 18, 30, 42)
    # Back horizontal crossbar (3/4 depth)
    cv.hline(5, 44, 6, c("cedar", 5))
    cv.hline(5, 44, 7, c("wood", 3))
    cv.hline(5, 44, 15, c("cedar", 4))
    cv.hline(5, 44, 16, c("wood", 2))

    for sx in stakes:
        # Diagonal back strut hint
        for k in range(6):
            cv.px(sx + 2, 5 + k * 2, c("wood", 2))
            cv.px(sx + 3, 5 + k * 2 + 1, c("wood", 1))
        # Main front stake (2px wide + dark right contour)
        cv.vline(sx - 1, 3, 28, c("wood", 1))
        cv.vline(sx, 3, 28, c("cedar", 5))
        cv.vline(sx + 1, 3, 28, c("wood", 3))
        # Top chamfered stake tip (3/4 top dot)
        cv.rect(sx - 1, 2, sx + 2, 3, c("cedar", 6))
        # Hemp twine ties at crossbars
        for ty in (6, 15):
            cv.rect(sx - 1, ty, sx + 2, ty + 2, c("straw", 4))
            cv.px(sx + 1, ty + 1, c("straw", 2))

    # Climbing tomato vine bushes along the 4 stakes & crossbars
    bushes = [
        (8, 12, 5, 5), (17, 11, 5, 5), (31, 11, 5, 5), (40, 12, 5, 5),
        (11, 19, 6, 5), (24, 18, 6, 5), (37, 19, 6, 5),
        (7, 22, 4, 4), (19, 22, 5, 4), (31, 22, 5, 4), (41, 22, 4, 4),
    ]
    for bx, by, brx, bry in bushes:
        draw_leaf_cluster(cv, bx, by, brx, bry, "foliage", seed=bx * 3 + by)

    # Re-expose crisp stake tops & glimpses of crossbars for clear trellis readability
    for sx in stakes:
        cv.rect(sx, 3, sx + 1, 7, c("cedar", 5))
        cv.rect(sx + 1, 3, sx + 2, 7, c("wood", 3))
        cv.rect(sx - 1, 6, sx + 2, 8, c("straw", 4))

    # Tiny yellow tomato flowers near upper canopy
    for fx, fy in ((13, 8), (26, 9), (38, 8)):
        cv.px(fx, fy, c("yellow", 5))
        cv.px(fx + 1, fy, c("yellow", 4))

    # Clusters of glossy red cherry & vine tomatoes hanging down!
    tomatoes = [
        (9, 14), (11, 16), (8, 21),
        (16, 14), (19, 16), (21, 21), (17, 23),
        (25, 15), (29, 13), (32, 16), (28, 21),
        (36, 15), (40, 14), (42, 17), (38, 22),
    ]
    for idx, (tx, ty) in enumerate(tomatoes):
        ripening = (idx in (4, 11))  # 2 orange-gold ripening tomatoes for natural charm
        r_name = "orange" if ripening else "red"
        # 3x3 plump berry with green calyx + glossy white-peach highlight
        cv.rect(tx - 1, ty, tx + 2, ty + 3, c(r_name, 3))
        cv.px(tx + 1, ty + 2, c(r_name, 1))
        cv.px(tx, ty + 2, c(r_name, 2))
        cv.px(tx - 1, ty, c(r_name, 5))
        cv.px(tx, ty, c(r_name, 4))
        cv.px(tx, ty - 1, c("foliage", 5))  # calyx stem
    return cv


# ---------------------------------------------------------------------------
# 4. fm-crop-corn-stalks (organic, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def draw_corn_stalk(cv: Canvas, x: int, y_top: int, y_bot: int, cob_side: int, is_front: bool) -> None:
    """Single tall corn stalk with golden tassel, arching ribbon leaves & peeled golden cob."""
    # Stalk column
    for y in range(y_top + 5, y_bot):
        node = ((y - y_top) % 7 == 0)
        cv.px(x - 1, y, c("foliage", 5 if is_front else 4) if not node else c("straw", 3))
        cv.px(x, y, c("foliage", 3 if is_front else 2))
        cv.px(x + 1, y, c("foliage", 1))

    # Branched golden tassel at top (3/4 radiating plumes)
    ty = y_top
    for dx, dy in ((-3, 3), (-2, 2), (-1, 1), (0, 0), (1, 1), (2, 2), (3, 3), (0, 2), (-2, 4), (2, 4)):
        cv.px(x + dx, ty + dy, c("yellow", 5 if dy <= 1 else 4))
        cv.px(x + dx, ty + dy + 1, c("straw", 3 if dx <= 0 else 2))

    # Broad arching corn leaves left & right at 3 heights
    for li, ly in enumerate((y_top + 9, y_top + 17, y_top + 25)):
        if ly >= y_bot - 2:
            continue
        for side in (-1, 1):
            span = 6 if li == 1 else 5
            for s in range(1, span + 1):
                arc_y = ly - (1 if s <= 3 else 0) + (s - 3 if s > 3 else 0)
                lx = x + side * s
                top_hi = 5 if (is_front and s <= 3) else 4
                bot_sh = 2 if is_front else 1
                cv.px(lx, arc_y, c("foliage", top_hi if side == -1 or s <= 2 else 3))
                cv.px(lx, arc_y + 1, c("foliage", bot_sh))

    # Plump peeled golden corn cob angled out from stalk
    cy = y_top + 14 + (2 if cob_side < 0 else 0)
    cx = x + cob_side * 2
    # Husk cradle around base of cob
    cv.rect(cx - 2, cy + 4, cx + 3, cy + 7, c("foliage", 4))
    cv.px(cx - 2, cy + 3, c("foliage", 5))
    cv.px(cx + 2, cy + 3, c("foliage", 2))
    cv.px(cx + cob_side * 2, cy + 5, c("straw", 4))
    # Golden kernel grid (4x6 cob)
    cv.rect(cx - 2, cy - 1, cx + 3, cy + 5, c("yellow", 1))  # soft dark border
    for ky in range(5):
        for kx in (-1, 0, 1):
            checker = (kx + ky) % 2 == 0
            shade = 5 if (kx <= 0 and ky <= 2 and checker) else (4 if checker else 3)
            if kx == 1 and ky >= 3:
                shade = 2
            cv.px(cx + kx, cy + ky, c("yellow", shade))
    # Brown-gold corn silk tuft at tip
    cv.px(cx, cy - 2, c("orange", 3))
    cv.px(cx + cob_side, cy - 2, c("straw", 4))


def make_corn_stalks() -> Canvas:
    cv = Canvas(3, 3)
    draw_tilled_bed(cv, 3, 33, 45, 46, furrows=(39,))

    # Back row of 4 tall stalks
    for i, sx in enumerate((9, 19, 29, 39)):
        draw_corn_stalk(cv, sx, 3 + (i % 2), 37, cob_side=(1 if i % 2 == 0 else -1), is_front=False)

    # Front row of 4 tall stalks (offset slightly in X & lower in Y for clear 3/4 depth)
    for i, sx in enumerate((12, 22, 31, 40)):
        draw_corn_stalk(cv, sx, 10 + ((i + 1) % 2), 43, cob_side=(-1 if i % 2 == 0 else 1), is_front=True)

    # Hilled soil mounds around front stalk roots
    for sx in (12, 22, 31, 40):
        cv.rect(sx - 2, 42, sx + 3, 44, c("soil", 3))
        cv.hline(sx - 2, sx + 3, 44, c("soil", 1))
    return cv


# ---------------------------------------------------------------------------
# 5. fm-crop-strawberry-rows (organic, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def make_strawberry_rows() -> Canvas:
    cv = Canvas(3, 2)
    # Outer garden plot shadow & dark furrow channel between 2 raised straw-mulched ridges
    draw_tilled_bed(cv, 2, 5, 46, 30, furrows=(16, 17))

    ridges = [
        (5, 15, False),  # back raised ridge
        (18, 29, True),  # front raised ridge
    ]
    for ry0, ry1, is_front in ridges:
        # Warm golden-straw mulch topping on each ridge (classic strawberry bed!)
        for y in range(ry0 + 1, ry1 - 2):
            for x in range(4, 44):
                if (x + y * 2) % 3 == 0:
                    cv.px(x, y, c("straw", 3 if y < ry0 + 4 else 2))
                elif (x * 3 + y) % 5 == 0:
                    cv.px(x, y, c("straw", 4))

        # 5 lush strawberry leaf rosettes along each ridge
        for i in range(5):
            px_c = 7 + i * 8 + (1 if is_front else 0)
            py_c = ry0 + 4
            draw_leaf_cluster(cv, px_c, py_c, 4, 3, "foliage", seed=px_c + ry0)
            # Serrated bright trifoliate leaf accents
            cv.px(px_c - 2, py_c - 1, c("foliage", 6))
            cv.px(px_c + 1, py_c - 2, c("foliage", 5))

            # Cute 5-petal white strawberry blossom + yellow center
            fx = px_c + (-2 if i % 2 == 0 else 2)
            fy = py_c - 1
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                cv.px(fx + dx, fy + dy, c("white", 6))
            cv.px(fx, fy, c("yellow", 4))

            # 2 plump red strawberries draping down the sunny front bank of each plant!
            for b_off, by_off in ((-2, 3), (2, 4)):
                bx = px_c + b_off
                by = py_c + by_off
                # Berry shadow on straw/soil
                cv.px(bx + 1, by + 3, c("soil", 0))
                # Plump 3x3 heart-shaped red berry
                cv.rect(bx - 1, by, bx + 2, by + 2, c("red", 3))
                cv.px(bx, by + 2, c("red", 2))
                cv.px(bx + 1, by + 1, c("red", 1))
                cv.px(bx - 1, by, c("red", 5))
                # Tiny golden seed speck + green leafy cap
                cv.px(bx, by + 1, c("straw", 5))
                cv.px(bx, by - 1, c("foliage", 5))
    return cv


# ---------------------------------------------------------------------------
# 6. fm-crop-sunflower-bed (organic, 3x3 = 48x48)
# ---------------------------------------------------------------------------

def draw_sunflower_head(cv: Canvas, cx: int, cy: int, r_pet: int, r_disk: int) -> None:
    """Radiant 3/4-tilted golden sunflower bloom with dark roasted seed disk."""
    # Slightly elliptical 3/4 tilt (ry = rx - 1)
    ry_p = max(4, r_pet - 1)
    ry_d = max(2, r_disk - 1)
    # 12 pointed golden petals around corona
    for deg in range(0, 360, 24):
        rad = math.radians(deg)
        for step in range(r_disk, r_pet + 2):
            px_x = round(cx + math.cos(rad) * step)
            px_y = round(cy + math.sin(rad) * step * (ry_p / r_pet))
            upper_left = (math.cos(rad) + math.sin(rad) < 0.2)
            if step >= r_pet + 1:
                col = c("yellow", 5 if upper_left else 3)
            elif step == r_disk:
                col = c("orange", 4 if upper_left else 2)
            else:
                col = c("yellow", 5 if upper_left else 4)
            cv.px(px_x, px_y, col)

    # Fill inner petal ring so there are no gaps
    for dy in range(-ry_p + 1, ry_p):
        for dx in range(-r_pet + 1, r_pet):
            nd = (dx / r_pet) ** 2 + (dy / ry_p) ** 2
            if nd <= 0.78:
                cv.px(cx + dx, cy + dy, c("yellow", 5 if dx + dy <= 0 else 3))

    # Orange inner ring halo around seed disk
    cv.ellipse_fill(cx, cy, r_disk + 0.8, ry_d + 0.8, c("orange", 3))
    # Dark brown seed disk with spiral stipple
    for dy in range(-ry_d, ry_d + 1):
        for dx in range(-r_disk, r_disk + 1):
            if (dx / max(1, r_disk)) ** 2 + (dy / max(1, ry_d)) ** 2 <= 1.05:
                stipple = (dx + dy) % 2 == 0
                if dy >= ry_d - 1 or dx >= r_disk - 1:
                    col = c("darkwood", 1)
                elif stipple and dx + dy < 1:
                    col = c("wood", 4)
                else:
                    col = c("darkwood", 3)
                cv.px(cx + dx, cy + dy, col)


def make_sunflower_bed() -> Canvas:
    cv = Canvas(3, 3)
    # Rustic low timber-edged flowerbed at bottom (3/4 top soil + wood curb)
    cv.drop_shadow(5, 37, 46, 46, c("asphalt", 0))
    draw_tilled_bed(cv, 3, 28, 45, 44)
    # Low cedar timber curb framing front & sides
    cv.outline_box(3, 39, 45, 45, c("wood", 3), c("wood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    for px_post in (3, 23, 43):
        cv.rect(px_post, 38, px_post + 2, 45, c("cedar", 4))
        cv.px(px_post, 38, c("cedar", 6))

    # Tall leafy stems & broad heart-shaped sunflower foliage mass
    blooms = [
        # (cx, cy, stem_bot, r_pet, r_disk) — back to front
        (11, 10, 34, 6, 3),
        (25, 9,  34, 6, 3),
        (38, 11, 35, 6, 3),
        (18, 19, 38, 6, 3),
        (32, 20, 38, 6, 3),
        (10, 27, 40, 6, 3),
        (24, 28, 40, 6, 3),
        (38, 28, 40, 5, 2),
    ]
    for cx, cy, sbot, _, _ in blooms:
        cv.vline(cx - 1, cy + 4, sbot, c("foliage", 4))
        cv.vline(cx, cy + 4, sbot, c("foliage", 2))
        cv.vline(cx + 1, cy + 4, sbot, c("foliage", 1))
        draw_leaf_cluster(cv, cx - 4, cy + 10, 4, 3, "foliage", seed=cx)
        draw_leaf_cluster(cv, cx + 4, cy + 11, 4, 3, "foliage", seed=cx + 5)

    for cx, cy, _, rp, rd in blooms:
        draw_sunflower_head(cv, cx, cy, rp, rd)

    # Drape a couple lower leaves slightly over the wooden curb so it feels organic
    for lx in (9, 20, 34):
        cv.rect(lx, 38, lx + 3, 40, c("foliage", 4))
        cv.rect(lx + 1, 40, lx + 3, 41, c("foliage", 2))
    return cv


# ---------------------------------------------------------------------------
# 7. fm-crop-grape-trellis (structure, 4x3 = 64x48)
# ---------------------------------------------------------------------------

def draw_grape_bunch(cv: Canvas, cx: int, ty: int, big: bool = True) -> None:
    """Juicy solid conical royal-purple grape cluster hanging below arbor beam."""
    widths = (3, 3, 2, 2, 1, 1) if big else (2, 2, 2, 1, 1)
    cv.px(cx, ty - 1, c("wood", 3))
    # Fill dark purple-wine core first so zero transparent pinholes appear inside cluster
    for ry, hw in enumerate(widths):
        cv.hline(cx - hw, cx + hw + 1, ty + ry, c("ink", 1))
        cv.hline(cx - hw, cx + hw + 1, ty + ry + 1, c("ink", 0))
    # Sculpt individual round 2x2 berries on top
    berry_rows = [
        (-2, 0, 2), (-3, -1, 1), (-2, 0, 2), (-1, 1), (0,)
    ] if big else [
        (-1, 1), (-2, 0, 2), (-1, 1), (0,)
    ]
    for ry, dxs in enumerate(berry_rows):
        by = ty + ry * 2
        for dx in dxs:
            bx = cx + dx
            cv.px(bx, by, c("pink", 3 if dx <= 0 else 2))
            cv.px(bx + 1, by, c("pink", 1))
            cv.px(bx, by + 1, c("pink", 1 if dx <= 0 else 0))
            cv.px(bx + 1, by + 1, c("ink", 0))
            if dx <= 0 and ry <= 2:
                cv.px(bx, by, c("pink", 4))


def make_grape_trellis() -> Canvas:
    cv = Canvas(4, 3)

    # Ground contact shadows under back & front posts + dappled arbor shade
    cv.drop_shadow(8, 33, 57, 37, c("asphalt", 0))
    cv.drop_shadow(4, 41, 61, 46, c("asphalt", 0))

    # Back 2 timber posts (x=10..13, 50..53, y=10..35)
    for bx in (10, 50):
        # Stone plinth base
        cv.outline_box(bx - 1, 31, bx + 5, 36, c("stone", 3), c("stone", 1), hi=c("stone", 5))
        cv.vline(bx, 9, 32, c("wood", 1))
        cv.vline(bx + 1, 9, 32, c("cedar", 3))
        cv.vline(bx + 2, 9, 32, c("wood", 2))
        cv.vline(bx + 3, 9, 32, c("wood", 0))

    # Back horizontal beam (y=7..10)
    cv.outline_box(6, 7, 58, 11, c("wood", 3), c("wood", 1), hi=c("cedar", 4))

    # 3/4 Overhead Pergola Roof Lattice (y=3..18 — wide visible 3/4 top plane!)
    # 7 sloped cross-rafters running from back (y=4) forward-downward to front overhang (y=17)
    for rx_i in range(7):
        rx_back = 8 + rx_i * 8
        rx_front = 5 + rx_i * 9
        for step in range(14):
            t = step / 13.0
            rx = round(rx_back * (1 - t) + rx_front * t)
            ry = 4 + step
            cv.px(rx - 1, ry, c("wood", 1))
            cv.px(rx, ry, c("cedar", 5))
            cv.px(rx + 1, ry, c("cedar", 4))
            cv.px(rx + 2, ry, c("wood", 2))

    # Horizontal top purlin slats across roof plane (y=6, 10, 13)
    for py in (6, 10, 13):
        cv.hline(4, 60, py, c("cedar", 6 if py == 6 else 5))
        cv.hline(4, 60, py + 1, c("wood", 3))
        cv.hline(4, 60, py + 2, c("wood", 1))

    # Front arched header beam (x=3..61, y=14..19, subtle arch rise in center!)
    for x in range(3, 61):
        arch = int(2.5 * (1.0 - ((x - 32) / 29.0) ** 2))
        by = 16 - arch
        cv.px(x, by - 1, c("wood", 1))
        cv.px(x, by, c("cedar", 6))      # sunlit top edge
        cv.px(x, by + 1, c("cedar", 4))  # front face
        cv.px(x, by + 2, c("wood", 3))
        cv.px(x, by + 3, c("wood", 1))   # bottom shadow edge

    # Front 2 stout timber posts (x=5..9, 55..59, y=15..44) + knee braces + stone plinths
    for fx, brace_dir in ((5, 1), (55, -1)):
        # Diagonal knee brace up to front beam
        for k in range(6):
            kx = fx + (4 if brace_dir > 0 else -1) + brace_dir * k
            ky = 23 - k
            cv.px(kx, ky, c("cedar", 4))
            cv.px(kx, ky + 1, c("wood", 2))
            cv.px(kx, ky + 2, c("wood", 1))
        # Post shaft
        cv.vline(fx, 15, 40, c("wood", 1))
        cv.vline(fx + 1, 15, 40, c("cedar", 5))
        cv.vline(fx + 2, 15, 40, c("cedar", 4))
        cv.vline(fx + 3, 15, 40, c("wood", 3))
        cv.vline(fx + 4, 15, 40, c("wood", 0))
        # Stone plinth block at base
        cv.outline_box(fx - 1, 39, fx + 6, 45, c("stone", 4), c("stone", 1), hi=c("stone", 6), sh=c("stone", 2))

    # Gnarled woody grapevine trunks twisting up the front posts
    for vx_base, vdir in ((9, 1), (54, -1)):
        for vy in range(18, 42):
            wx = vx_base + int(math.sin(vy * 0.45) * 1.5)
            cv.px(wx, vy, c("wood", 4))
            cv.px(wx + vdir, vy, c("darkwood", 2))

    # Lush multi-lobed grapevine leaf canopy draped across top lattice (leaving wood glimpses!)
    vine_lobes = [
        (16, 8, 7, 4), (28, 7, 8, 4), (42, 8, 7, 4),
        (12, 13, 6, 4), (24, 12, 7, 4), (36, 12, 7, 4), (49, 13, 6, 4),
        (20, 16, 5, 3), (32, 15, 6, 3), (44, 16, 5, 3),
    ]
    for lx, ly, lrx, lry in vine_lobes:
        draw_leaf_cluster(cv, lx, ly, lrx, lry, "foliage", seed=lx + ly)

    # Re-expose outer rafter tails so wooden pergola structure is unmistakable!
    for rx_front in (5, 14, 50, 59):
        cv.rect(rx_front, 16, rx_front + 2, 19, c("cedar", 5))
        cv.px(rx_front + 2, 18, c("wood", 1))

    # 7 heavy purple grape clusters hanging beneath the arbor!
    bunches = [
        (14, 19, True), (22, 18, False), (28, 18, True),
        (35, 17, True), (42, 18, False), (49, 19, True),
        (19, 23, False), (45, 23, False),
    ]
    for gx, gy, is_big in bunches:
        draw_grape_bunch(cv, gx, gy, big=is_big)

    return cv


# ---------------------------------------------------------------------------
# 8 & 9. Orchard Trees (3x4 = 48x64, urbanClass="tree-boulevard")
# Anchored strictly to `references/mc-c-city-tree-keyaki.png` (NO smooth balls!)
# ---------------------------------------------------------------------------

def draw_keyaki_style_orchard_tree(cv: Canvas, variant: str) -> None:
    """Multi-lobed clustered leaf canopy + furrowed root-flared trunk + serrated shadow."""
    # 1. Serrated/dappled ground shadow ellipse (matching mc-c-city-tree-keyaki y=52..62)
    for y in range(52, 62):
        for x in range(8, 41):
            nd = ((x - 24.5) / 15.5) ** 2 + ((y - 57.0) / 4.8) ** 2
            zig = ((x + y) % 2) * 0.14
            if nd <= 0.86 + zig:
                cv.px(x, y, c("asphalt", 0))
            elif nd <= 1.04 + zig and (x + y) % 2 == 0:
                cv.px(x, y, c("asphalt", 1))

    # 2. Sturdy furrowed bark trunk with root flare (y=37..60, x=19..29)
    trunk_ramp = "wood" if variant == "apple" else "cha"
    for y in range(37, 60):
        flare = max(0, (y - 51) // 2)
        lx = 21 - flare
        rx = 27 + flare
        for x in range(lx, rx):
            if x == lx:
                col = c(trunk_ramp, 1)
            elif x == rx - 1:
                col = c("darkwood", 0)
            elif x <= lx + 2:
                col = c(trunk_ramp, 5 if (y + x) % 4 != 0 else 4)
            elif x == 23 and y in (46, 47, 52):
                col = c("darkwood", 1)  # bark knot/furrow
            elif x <= 24:
                col = c(trunk_ramp, 4 if y % 3 != 0 else 3)
            else:
                col = c(trunk_ramp, 2 if y % 2 == 0 else 1)
            cv.px(x, y, col)

    # Upper branch fork peeking into lower canopy recesses
    for k in range(6):
        cv.rect(20 - k, 39 - k, 22 - k, 41 - k, c(trunk_ramp, 3))
        cv.rect(26 + k, 39 - k, 28 + k, 41 - k, c(trunk_ramp, 2))

    # 3. Sculpted 9-lobe irregular canopy with distinct Keyaki scalloped silhouette notches!
    if variant == "apple":
        lobes = [
            # (cx, cy, rx, ry, tier)  tier: 0=deep lower bough, 1=mid lobe, 2=sunlit crown
            (11, 32, 8,  6, 0),
            (37, 33, 8,  6, 0),
            (24, 35, 8,  6, 0),
            (9,  21, 7,  7, 1),
            (38, 21, 8,  7, 1),
            (24, 25, 10, 8, 1),
            (14, 15, 8,  7, 2),
            (34, 15, 8,  7, 2),
            (24, 8,  7,  6, 2),
        ]
    else:
        # Graceful spreading peach crown with clear multi-bough indentations
        lobes = [
            (11, 33, 8,  6, 0),
            (37, 33, 8,  6, 0),
            (24, 35, 8,  6, 0),
            (8,  22, 7,  6, 1),
            (39, 22, 7,  6, 1),
            (24, 24, 10, 8, 1),
            (14, 14, 8,  6, 2),
            (34, 15, 8,  6, 2),
            (24, 8,  7,  6, 2),
        ]

    for idx, (cx, cy, rx, ry, tier) in enumerate(lobes):
        # Carve dark underside pocket below upper/mid lobes so overlapping boughs separate cleanly!
        if tier >= 1:
            for dx in range(-rx + 1, rx):
                for dy in range(ry - 2, ry + 2):
                    if (dx / rx) ** 2 + ((dy - 1) / max(2, ry * 0.5)) ** 2 <= 1.0:
                        if cv.get(cx + dx, cy + dy)[3] > 0:
                            cv.px(cx + dx, cy + dy, c("foliage", 0 if dy >= ry else 1))

        # Irregular leaf-tufted lobe body (jagged 2-3px leaf tips around perimeter!)
        for dy in range(-ry - 2, ry + 2):
            for dx in range(-rx - 2, rx + 2):
                # Multi-frequency leaf-tuft perturbation -> serrated foliage silhouette like Keyaki
                ang_hash = ((dx * 7 + dy * 13 + idx * 17) % 7) - 3
                tuft = ang_hash * 0.065
                nd = (dx / rx) ** 2 + (dy / ry) ** 2
                if nd > 1.0 + tuft:
                    continue
                px_x, px_y = cx + dx, cy + dy
                if nd > 0.76 + tuft * 0.6:
                    # Outer leaf tips: dark green contour on right/bottom, rich mid-green on sunlit upper-left
                    is_ul = (dx + dy < -2 and tier >= 1)
                    ci = 3 if is_ul else (1 if dx < rx // 2 and dy < ry // 2 else 0)
                    cv.px(px_x, px_y, c("foliage", ci))
                else:
                    # Clustered 2x3px leaf tufts (zero smooth radial gradient!)
                    cl = ((px_x // 2) * 11 + (px_y // 2) * 7 + idx * 5) % 8
                    bias = (1 if tier == 2 else (0 if tier == 1 else -1))
                    if dx + dy < -rx * 0.35:
                        ci = 6 if (cl in (0, 1) and tier == 2) else (5 if cl < 6 else 4)
                    elif dx + dy < ry * 0.25:
                        ci = 4 + max(0, bias) if cl < 3 else (3 if cl < 6 else 2)
                    else:
                        ci = 2 if cl < 4 else 1
                    ci = max(1, min(6, ci))
                    cv.px(px_x, px_y, c("foliage", ci))

        # Extra crisp 2x2 leaf tuft highlights on upper-left of mid/upper lobes
        if tier >= 1:
            for k in range(4):
                hx = cx - rx // 2 + k * 3
                hy = cy - ry // 2 + (k % 2) * 2
                cv.rect(hx, hy, hx + 2, hy + 2, c("foliage", 6 if tier == 2 and k < 2 else 5))

    # Deep cool leaf-pocket crevices between major boughs (matching Keyaki interior depth)
    crevices = [(19, 18), (28, 19), (16, 28), (24, 30), (31, 28), (21, 35)]
    for kx, ky in crevices:
        cv.rect(kx, ky, kx + 3, ky + 2, c("foliage", 0))
        cv.rect(kx - 1, ky + 1, kx + 2, ky + 3, c("foliage", 1))


def make_apple_orchard_tree() -> Canvas:
    cv = Canvas(3, 4)
    draw_keyaki_style_orchard_tree(cv, "apple")

    # 12 plump glossy red orchard apples nestled in foliage pockets!
    apples = [
        (22, 8), (14, 14), (27, 13), (34, 16),
        (9, 22), (19, 22), (30, 22), (39, 23),
        (13, 32), (23, 33), (34, 32), (26, 27),
    ]
    for ax, ay in apples:
        # Dark leaf pocket shadow behind/under apple
        cv.rect(ax - 1, ay + 2, ax + 3, ay + 4, c("foliage", 0))
        # 4x4 plump red apple with dimpled stem & bright highlight
        cv.rect(ax - 1, ay, ax + 3, ay + 3, c("red", 3))
        cv.px(ax - 1, ay + 2, c("red", 2))
        cv.px(ax + 2, ay + 2, c("red", 1))
        cv.px(ax + 2, ay + 1, c("red", 2))
        cv.px(ax, ay + 3, c("red", 1))
        cv.px(ax + 1, ay + 3, c("red", 1))
        cv.px(ax - 1, ay, c("red", 5))      # crisp top-left shine
        cv.px(ax, ay, c("red", 4))
        cv.px(ax + 1, ay - 1, c("wood", 1)) # tiny stem
        cv.px(ax, ay - 1, c("foliage", 5))  # leaf overhang
    return cv


def make_peach_blossom_tree() -> Canvas:
    cv = Canvas(3, 4)
    draw_keyaki_style_orchard_tree(cv, "peach")

    # Soft pink peach blossom clusters crowning sunlit bough tips!
    blossoms = [
        (20, 6), (27, 7), (12, 11), (18, 12), (31, 11), (36, 13),
        (8, 19), (24, 16), (40, 19), (15, 25), (33, 25), (10, 30), (38, 30),
    ]
    for bx, by in blossoms:
        cv.px(bx - 1, by, c("pink", 5))
        cv.px(bx + 1, by, c("pink", 4))
        cv.px(bx, by - 1, c("white", 6))
        cv.px(bx, by + 1, c("pink", 3))
        cv.px(bx, by, c("pink", 2))

    # 11 plump blushing pink-gold ripe peaches nestled among the leaves!
    peaches = [
        (24, 10), (14, 16), (33, 17),
        (10, 24), (20, 22), (29, 22), (38, 25),
        (14, 33), (24, 32), (34, 33), (25, 27),
    ]
    for px_x, px_y in peaches:
        cv.rect(px_x - 1, px_y + 2, px_x + 3, px_y + 4, c("foliage", 0))
        # Plump 4x4 blushing peach: warm cream-peach sunlit left cheek -> rose-pink right blush
        cv.rect(px_x - 1, px_y, px_x + 3, px_y + 3, c("pink", 4))
        cv.px(px_x - 1, px_y, c("cream", 5))      # golden-peach highlight
        cv.px(px_x, px_y, c("pink", 5))
        cv.px(px_x - 1, px_y + 1, c("orange", 5)) # warm peach glow
        cv.px(px_x + 2, px_y + 1, c("pink", 3))
        cv.px(px_x + 2, px_y + 2, c("pink", 2))   # deep rose blush
        cv.px(px_x, px_y + 3, c("pink", 2))
        cv.px(px_x + 1, px_y + 3, c("pink", 3))   # subtle pointed peach tip!
        cv.px(px_x, px_y - 1, c("foliage", 5))
    return cv


# ---------------------------------------------------------------------------
# 10. fm-prop-scarecrow (prop, 2x3 = 32x48)
# ---------------------------------------------------------------------------

def make_scarecrow() -> Canvas:
    cv = Canvas(2, 3)

    # Ground shadow & mounded soil + straw base (y=39..46)
    cv.ellipse_fill(17, 44, 9, 2.6, c("asphalt", 0))
    cv.ellipse_fill(16, 43, 7, 2.5, c("soil", 2))
    cv.ellipse_fill(15, 42, 6, 2.0, c("soil", 3))
    for sx, sy in ((11, 41), (13, 40), (18, 41), (20, 42), (14, 43)):
        cv.px(sx, sy, c("straw", 4))

    # Central wooden post (x=15..17, y=10..43)
    cv.vline(14, 28, 43, c("wood", 1))
    cv.vline(15, 28, 43, c("cedar", 5))
    cv.vline(16, 28, 43, c("wood", 3))
    cv.vline(17, 28, 43, c("wood", 0))

    # Horizontal crossbar arm pole (x=3..29, y=19..22)
    cv.hline(3, 29, 19, c("cedar", 5))
    cv.hline(3, 29, 20, c("wood", 3))
    cv.hline(3, 29, 21, c("wood", 1))

    # Straw wisps poking out of left & right cuffs and bottom trouser hems!
    for wx in (2, 3, 4):
        cv.px(wx, 18 + (wx % 2), c("straw", 5))
        cv.px(wx, 20 + (wx % 2), c("yellow", 4))
        cv.px(wx, 22, c("straw", 3))
    for wx in (27, 28, 29):
        cv.px(wx, 18 + (wx % 2), c("straw", 5))
        cv.px(wx, 20 + (wx % 2), c("yellow", 4))
        cv.px(wx, 22, c("straw", 3))

    # Plaid flannel shirt (red & cream/navy check! Sleeves x=5..27, torso x=11..21, y=18..29)
    for y in range(18, 29):
        x_lo = 5 if y <= 23 else 11
        x_hi = 27 if y <= 23 else 21
        for x in range(x_lo, x_hi):
            border = (x == x_lo or x == x_hi - 1 or (y == 23 and (x < 11 or x >= 21)))
            if border:
                cv.px(x, y, c("red", 0))
            else:
                gx, gy = (x % 3 == 0), (y % 3 == 0)
                if gx and gy:
                    col = c("cream", 5)
                elif gx or gy:
                    col = c("red", 2 if x > 17 else 3)
                else:
                    col = c("red", 4 if x < 16 else 3)
                cv.px(x, y, col)

    # Patched blue denim overalls bib & legs (x=12..20, y=23..35)
    cv.rect(12, 24, 20, 31, c("blue", 3))
    cv.vline(12, 20, 35, c("blue", 1))  # left strap & outer edge
    cv.vline(13, 20, 25, c("blue", 4))  # left strap
    cv.vline(18, 20, 25, c("blue", 3))  # right strap
    cv.vline(19, 20, 35, c("blue", 1))
    # Overall trouser legs + straw stuffing at hem
    cv.rect(12, 30, 15, 35, c("blue", 3))
    cv.rect(17, 30, 20, 35, c("blue", 2))
    cv.rect(13, 27, 15, 29, c("straw", 4))  # cute stitched patch!
    cv.px(13, 24, c("yellow", 5))           # brass button
    cv.px(18, 24, c("yellow", 5))
    for sx in (12, 14, 17, 19):
        cv.px(sx, 35, c("straw", 4))
        cv.px(sx, 36, c("straw", 2))

    # Red neckerchief collar (y=17..19)
    cv.hline(12, 20, 18, c("red", 4))
    cv.px(16, 19, c("red", 5))

    # Smiling burlap sack head (x=11..21, y=9..18)
    for y in range(9, 18):
        for x in range(11, 21):
            if (x in (11, 20) and y in (9, 17)):
                continue
            if x == 11 or y == 17 or x == 20:
                cv.px(x, y, c("straw", 1) if x >= 19 or y == 17 else c("cream", 2))
            else:
                cv.px(x, y, c("cream", 4 if x < 17 and y < 15 else 3))
    # Button eyes, rosy cheeks & stitched smile!
    cv.px(13, 12, c("darkwood", 0))
    cv.px(18, 12, c("darkwood", 0))
    cv.px(12, 14, c("orange", 4))
    cv.px(19, 14, c("orange", 4))
    for sx in range(14, 18):
        cv.px(sx, 15, c("darkwood", 1))
    cv.px(13, 14, c("darkwood", 1))
    cv.px(18, 14, c("darkwood", 1))

    # Wide-brimmed straw hat in 3/4 view (crown top visible y=2..7, red ribbon y=7, wide brim y=8..10)
    cv.ellipse_fill(16, 8.5, 9.5, 2.2, c("straw", 1))
    cv.ellipse_fill(16, 8.0, 9.0, 1.8, c("straw", 4))
    cv.hline(9, 23, 8, c("straw", 5))
    # Hat crown (x=12..20, y=2..8)
    cv.outline_box(12, 3, 21, 8, c("straw", 4), c("straw", 1), hi=c("yellow", 5))
    cv.hline(13, 20, 2, c("straw", 5))  # 3/4 sunlit crown top
    cv.hline(12, 21, 7, c("red", 3))    # red hatband ribbon
    cv.px(13, 7, c("red", 5))

    # Cheeky glossy black-slate crow perched on left outstretched arm (x=4..10, y=12..18)!
    cv.rect(5, 14, 9, 18, c("kuro", 1))     # body
    cv.rect(6, 15, 9, 17, c("kawara", 2))   # blue-slate wing sheen
    cv.px(6, 15, c("kawara", 4))            # wing highlight
    cv.rect(4, 17, 6, 19, c("kuro", 0))     # tail feathers drooping behind arm
    cv.rect(7, 12, 10, 15, c("kuro", 1))    # head facing right toward scarecrow!
    cv.px(8, 12, c("kawara", 3))            # head crown sheen
    cv.px(8, 13, c("white", 6))             # bright little crow eye
    cv.px(10, 13, c("yellow", 4))           # yellow beak!
    cv.px(11, 13, c("yellow", 3))
    cv.px(7, 18, c("orange", 3))            # tiny claws gripping arm
    return cv


# ---------------------------------------------------------------------------
# 11. fm-prop-beehive-pair (prop, 3x2 = 48x32)
# ---------------------------------------------------------------------------

def draw_langstroth_hive(
    cv: Canvas,
    x0: int,
    y_top: int,
    w: int,
    supers: int,
    body_ramp: str,
    roof_ramp: str,
) -> None:
    """3/4 stacked pastel wooden beehive with metal-capped roof, recessed grips & landing board."""
    x1 = x0 + w
    roof_h = 6  # visible 3/4 sloped metal roof cap
    super_h = 6
    y_body0 = y_top + roof_h
    y_bot = y_body0 + supers * super_h

    # Wooden pallet stand legs + shadow
    cv.drop_shadow(x0 + 1, y_bot, x1 + 2, y_bot + 4, c("asphalt", 0))
    cv.outline_box(x0, y_bot - 1, x1, y_bot + 2, c("wood", 3), c("wood", 1), hi=c("cedar", 5))
    cv.rect(x0 + 1, y_bot + 2, x0 + 4, y_bot + 4, c("wood", 2))
    cv.rect(x1 - 4, y_bot + 2, x1 - 1, y_bot + 4, c("wood", 1))

    # Stacked hive supers (brood boxes)
    for s in range(supers):
        sy0 = y_body0 + s * super_h
        sy1 = sy0 + super_h
        cv.outline_box(
            x0, sy0, x1, sy1,
            fill=c(body_ramp, 5),
            border=c(body_ramp, 1),
            hi=c(body_ramp, 6 if len(("" * 7)) == 0 and body_ramp in ("white", "cream") else 5),
            sh=c(body_ramp, 3),
        )
        # Right-side 3/4 subtle shade strip
        cv.vline(x1 - 2, sy0 + 1, sy1 - 1, c(body_ramp, 4))
        # Recessed handhold grip slot centered on front face
        gx0 = x0 + w // 2 - 2
        cv.hline(gx0, gx0 + 4, sy0 + 2, c(body_ramp, 1))
        cv.hline(gx0, gx0 + 4, sy0 + 3, c(body_ramp, 4))

    # Bottom bee entrance slot & projecting alighting board
    ex0 = x0 + 3
    ex1 = x1 - 3
    cv.hline(ex0, ex1, y_bot - 2, c("darkwood", 0))
    cv.hline(ex0 - 1, ex1 + 1, y_bot, c("cedar", 5))

    # Overhanging 3/4 pitched/beveled roof cap (top plane ~30% visible!)
    rx0, rx1 = x0 - 1, x1 + 1
    cv.outline_box(rx0, y_top + 1, rx1, y_body0 + 1, c(roof_ramp, 4), c(roof_ramp, 1), hi=c(roof_ramp, 5), sh=c(roof_ramp, 2))
    # Sunlit top roof deck
    cv.rect(rx0 + 1, y_top + 1, rx1 - 1, y_top + 4, c(roof_ramp, 5))
    cv.hline(rx0 + 2, rx1 - 2, y_top, c(roof_ramp, 4))
    cv.hline(rx0 + 2, rx1 - 2, y_top + 1, c("white", 6) if roof_ramp in ("teal", "pink") else c(roof_ramp, 5))


def make_beehive_pair() -> Canvas:
    cv = Canvas(3, 2)

    # Lush wildflower & clover patch beside the beehives (left & front margin)
    for gx, gy, gr in ((8, 26, 7), (22, 27, 8), (37, 27, 7)):
        cv.ellipse_fill(gx, gy, gr, 2.8, c("foliage", 2))
        cv.ellipse_fill(gx - 1, gy - 0.5, gr - 1.5, 2.0, c("foliage", 4))
    draw_leaf_cluster(cv, 3, 24, 3, 3, "foliage", seed=11)
    for fx, fy, fc in (
        (2, 22, c("pink", 5)), (4, 25, c("yellow", 5)), (19, 28, c("white", 6)),
        (21, 26, c("yellow", 5)), (35, 29, c("pink", 5)),
    ):
        cv.px(fx, fy, fc)
        cv.px(fx + 1, fy + 1, c("foliage", 5))

    # Hive 1 (left, taller 3-tier): pastel cream-white boxes + soft sky-teal roof
    draw_langstroth_hive(cv, x0=4, y_top=2, w=15, supers=3, body_ramp="cream", roof_ramp="teal")

    # Hive 2 (center, 2-tier): warm pastel buttercup-honey boxes + soft rose-pink roof
    draw_langstroth_hive(cv, x0=21, y_top=8, w=15, supers=2, body_ramp="yellow", roof_ramp="pink")

    # Right foreground: rustic wooden crate holding a glowing amber glass honey jar!
    cv.drop_shadow(37, 25, 46, 30, c("asphalt", 0))
    # Wooden mini crate/stool (x=37..46, y=21..29)
    cv.outline_box(37, 21, 46, 29, c("wood", 4), c("wood", 1), hi=c("cedar", 5), sh=c("wood", 2))
    cv.hline(38, 45, 22, c("cedar", 6))  # 3/4 top surface of crate
    cv.hline(38, 45, 25, c("wood", 2))   # slat line

    # Plump glass honey jar on top of crate (x=39..45, y=12..22)
    # Cloth-covered lid with red twine tie
    cv.rect(39, 12, 45, 15, c("cream", 5))
    cv.hline(40, 44, 12, c("white", 6))
    cv.hline(39, 45, 14, c("red", 3))    # red ribbon tie
    # Glowing golden honey inside glass jar
    cv.outline_box(39, 15, 45, 22, c("yellow", 4), c("orange", 1), hi=c("yellow", 5), sh=c("orange", 3))
    cv.vline(40, 16, 20, c("white", 6))  # crisp glass specular highlight!
    cv.px(42, 18, c("orange", 4))        # warm amber core

    # 3 tiny pixel honeybees buzzing cheerfully around the hives!
    for bx, by in ((17, 11), (28, 5), (39, 9)):
        cv.px(bx, by, c("yellow", 5))
        cv.px(bx + 1, by, c("darkwood", 1))
        cv.px(bx, by - 1, c("white", 6))      # tiny wing glint
        cv.px(bx + 1, by - 1, c("coolwhite", 5))
    return cv


# ---------------------------------------------------------------------------
# 12. fm-prop-sprinkler-rig (prop, 2x2 = 32x32)
# ---------------------------------------------------------------------------

def make_sprinkler_rig() -> Canvas:
    cv = Canvas(2, 2)

    # Octagonal/chamfered wet stone irrigation pad (x=4..28, y=16..29 — crisp 3/4 top + front!)
    for y in range(16, 30):
        for x in range(4, 29):
            cut = max(0, 8 - (x + (y - 16)), (x - 24) + (19 - y), 8 - (x + (29 - y)), (x - 24) + (y - 26))
            if cut > 1:
                continue
            if y == 29 or x == 28:
                cv.px(x, y, c("asphalt", 0))  # contact shadow
            elif y >= 26:
                # 3px front vertical stone thickness
                cv.px(x, y, c("stone", 1 if y == 28 or x in (4, 27) else 2))
            elif x in (4, 27) or y == 16 or cut == 1:
                cv.px(x, y, c("stone", 2 if y > 20 else 3))
            else:
                # Top stone surface with cross joint + wet dark splash ring
                dist = math.hypot(x - 16, (y - 21) * 1.4)
                if y == 17:
                    cv.px(x, y, c("stone", 6))
                elif x == 16 or y == 21:
                    cv.px(x, y, c("stone", 3))
                elif dist < 6.5:
                    # Damp stone darkened by water + puddle glints
                    cv.px(x, y, c("tile", 3) if (x + y) % 3 == 0 else c("stone", 3))
                else:
                    cv.px(x, y, c("stone", 5 if (x + y) % 4 != 0 else 4))

    # Sparkling wet puddles on the stone slab
    for px_x, px_y in ((9, 22), (10, 22), (21, 20), (22, 20), (20, 23), (21, 23)):
        cv.px(px_x, px_y, c("glass", 4))
    cv.px(9, 22, c("glass", 6))
    cv.px(21, 20, c("glass", 6))

    # Green garden supply hose curving in from left onto brass coupling
    hose = [(2, 23), (3, 23), (4, 22), (5, 22), (6, 21), (8, 21), (10, 21), (12, 21)]
    for hx, hy in hose:
        cv.px(hx, hy - 1, c("teal", 4))
        cv.px(hx, hy, c("teal", 2))
        cv.px(hx, hy + 1, c("teal", 0))

    # Cast-iron tripod flange & vertical steel riser pipe (x=14..18, y=10..22)
    cv.outline_box(12, 19, 20, 23, c("steel", 3), c("steel", 0), hi=c("steel", 5))
    cv.vline(15, 10, 20, c("steel", 5))
    cv.vline(16, 10, 20, c("steel", 3))
    cv.vline(17, 10, 20, c("steel", 1))

    # Polished brass rotary impact sprinkler head (y=6..11, x=10..22)
    # Brass collar
    cv.rect(14, 10, 19, 13, c("yellow", 3))
    cv.px(15, 10, c("yellow", 5))
    cv.px(18, 12, c("yellow", 1))
    # Twin angled brass nozzles + impact hammer arm
    cv.hline(10, 22, 8, c("yellow", 4))
    cv.hline(11, 21, 9, c("yellow", 2))
    cv.rect(14, 6, 18, 10, c("yellow", 4))
    cv.px(15, 6, c("yellow", 5))      # gleaming brass cap
    cv.px(17, 9, c("orange", 2))
    cv.px(10, 7, c("yellow", 5))      # left nozzle tip
    cv.px(21, 7, c("yellow", 5))      # right nozzle tip
    cv.px(19, 5, c("orange", 4))      # rotary spring counterweight

    # Crisp sparkling water spray arcs & droplets!
    left_arc = [(9, 6), (7, 5), (5, 5), (3, 6), (2, 8), (4, 10), (6, 8), (8, 11), (5, 14), (7, 17)]
    right_arc = [(22, 6), (24, 5), (26, 5), (28, 6), (29, 8), (27, 10), (25, 8), (24, 12), (26, 15), (23, 17)]
    for i, (wx, wy) in enumerate(left_arc + right_arc):
        cv.px(wx, wy, c("coolwhite", 5) if i % 3 == 0 else c("glass", 5 if i % 2 == 0 else 4))
    return cv


# ---------------------------------------------------------------------------
# 13. fm-fence-wood-h (structure, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def draw_ranch_rail_band(cv: Canvas, x0: int, x1: int, y0: int) -> None:
    """5px-tall 3/4 whitewashed ranch horizontal rail (2px top bevel + 2px front + 1px bottom border)."""
    cv.hline(x0, x1, y0, c("white", 1))          # crisp soft upper-back contour
    cv.hline(x0, x1, y0 + 1, c("white", 6))      # sunlit 3/4 top plane of rail!
    cv.hline(x0, x1, y0 + 2, c("cream", 5))      # warm whitewashed front face upper
    cv.hline(x0, x1, y0 + 3, c("white", 3))      # front face lower shade
    cv.hline(x0, x1, y0 + 4, c("white", 0))      # bottom rail contour
    # Subtle wood grain knots along rail
    for x in range(x0 + 3, x1 - 2, 11):
        cv.px(x, y0 + 2, c("cream", 3))
        cv.px(x + 1, y0 + 2, c("white", 4))


def draw_ranch_post(cv: Canvas, px0: int, y_top: int, y_bot: int) -> None:
    """6px-wide stout natural cedar/oak 3/4 square ranch post with chamfered pyramid cap."""
    px1 = px0 + 6
    # Post shaft
    for y in range(y_top + 3, y_bot):
        cv.px(px0, y, c("wood", 1))
        cv.px(px0 + 1, y, c("cedar", 5))
        cv.px(px0 + 2, y, c("cedar", 4 if y % 5 != 0 else 3))
        cv.px(px0 + 3, y, c("wood", 4))
        cv.px(px0 + 4, y, c("wood", 3))
        cv.px(px0 + 5, y, c("wood", 0))
    cv.hline(px0, px1, y_bot - 1, c("wood", 0))

    # 3/4 pyramid cap on top (sunlit top plane!)
    cv.hline(px0 + 1, px1 - 1, y_top, c("wood", 2))
    cv.hline(px0, px1, y_top + 1, c("cedar", 6))
    cv.px(px0, y_top + 1, c("wood", 2))
    cv.px(px1 - 1, y_top + 1, c("wood", 1))
    cv.hline(px0, px1, y_top + 2, c("cedar", 5))
    cv.px(px0, y_top + 2, c("wood", 1))
    cv.px(px1 - 1, y_top + 2, c("wood", 1))
    cv.hline(px0, px1, y_top + 3, c("wood", 2))


def make_fence_wood_h() -> Canvas:
    cv = Canvas(4, 2)

    # Continuous 3/4 ground shadow beneath rails & posts
    cv.rect(0, 27, 64, 29, c("asphalt", 0))
    for px0 in (3, 19, 39, 55):
        cv.rect(px0, 26, px0 + 8, 30, c("asphalt", 0))

    # 2 horizontal whitewashed rails spanning x=0..64 (seamless horizontal tiling!)
    draw_ranch_rail_band(cv, 0, 64, 10)  # upper rail y=10..15
    draw_ranch_rail_band(cv, 0, 64, 19)  # lower rail y=19..24

    # 4 stout natural cedar posts in front/mortised with wrought-iron bolt studs
    for px0 in (3, 19, 39, 55):
        draw_ranch_post(cv, px0, y_top=6, y_bot=29)
        # Iron carriage bolts at rail intersections + subtle rail shadow on right of post
        for ry in (12, 21):
            cv.px(px0 + 2, ry, c("steel", 1))
            cv.px(px0 + 3, ry, c("steel", 4))
        if px0 + 6 < 64:
            cv.vline(px0 + 6, 11, 14, c("white", 2))
            cv.vline(px0 + 6, 20, 23, c("white", 2))

        # Small pasture grass tufts & clover specks hugging post bases
        cv.px(px0 - 1, 27, c("foliage", 3))
        cv.px(px0 + 1, 28, c("foliage", 4))
        cv.px(px0 + 2, 27, c("foliage", 5))
        cv.px(px0 + 5, 28, c("foliage", 2))
    cv.px(21, 27, c("yellow", 5))  # tiny dandelion speck!
    return cv


# ---------------------------------------------------------------------------
# 14. fm-fence-wood-gate (structure, 4x2 = 64x32)
# ---------------------------------------------------------------------------

def make_fence_wood_gate() -> Canvas:
    cv = Canvas(4, 2)

    # Cobblestone gateway threshold path under gate opening (x=15..49, y=24..30)
    for y in range(24, 30):
        for x in range(15, 49):
            if y == 29:
                cv.px(x, y, c("asphalt", 0))
            elif (x - 15) % 6 == 0 or y in (24, 28):
                cv.px(x, y, c("stone", 2))
            else:
                cv.px(x, y, c("stone", 5 if y == 25 else 4))

    # Side fence rail stubs at x=0..10 and x=54..64 (aligns pixel-for-pixel with fm-fence-wood-h!)
    cv.rect(0, 27, 15, 29, c("asphalt", 0))
    cv.rect(49, 27, 64, 29, c("asphalt", 0))
    draw_ranch_rail_band(cv, 0, 11, 10)
    draw_ranch_rail_band(cv, 0, 11, 19)
    draw_ranch_rail_band(cv, 53, 64, 10)
    draw_ranch_rail_band(cv, 53, 64, 19)

    # Double swinging whitewashed & cedar Z-braced ranch gate leaves (x=16..31 and x=32..48, y=11..26)
    for lx0, lx1, is_left in ((16, 32, True), (32, 48, False)):
        # Vertical outer/inner gate stiles (warm whitewashed wood)
        cv.outline_box(lx0, 11, lx1, 26, c("white", 4), c("white", 1), hi=c("white", 6))
        # Open window slots between top, mid, and bottom gate rails (showing picket/Z-brace!)
        cv.rect(lx0 + 2, 14, lx1 - 2, 18, c("TRANSPARENT", 0) if False else (0, 0, 0, 0))
        cv.rect(lx0 + 2, 20, lx1 - 2, 24, c("TRANSPARENT", 0) if False else (0, 0, 0, 0))
        # Vertical middle picket slats inside gate leaf
        for vx in range(lx0 + 4, lx1 - 3, 3):
            cv.vline(vx, 14, 24, c("cream", 5))
            cv.vline(vx + 1, 14, 24, c("white", 2))
        # Warm natural cedar diagonal brace across each gate leaf!
        steps = lx1 - lx0 - 4
        for s in range(steps):
            bx = (lx0 + 2 + s) if is_left else (lx1 - 3 - s)
            by = 23 - int(s * 9 / max(1, steps - 1))
            cv.px(bx, by, c("cedar", 5))
            cv.px(bx, by + 1, c("wood", 3))

    # Central seam & wrought-iron ring latch between double gate leaves (x=31..33)
    cv.vline(31, 11, 26, c("white", 0))
    cv.rect(30, 17, 34, 20, c("steel", 2))
    cv.px(31, 17, c("steel", 5))
    cv.px(32, 20, c("steel", 4))  # iron drop ring

    # Two tall stout entrance gateposts (x=9..16 and x=48..55, y=4..29)
    for gx0 in (9, 48):
        cv.rect(gx0, 27, gx0 + 8, 30, c("asphalt", 0))
        for y in range(6, 29):
            cv.px(gx0, y, c("wood", 1))
            cv.px(gx0 + 1, y, c("cedar", 5))
            cv.px(gx0 + 2, y, c("cedar", 5 if y < 14 else 4))
            cv.px(gx0 + 3, y, c("cedar", 4))
            cv.px(gx0 + 4, y, c("wood", 4))
            cv.px(gx0 + 5, y, c("wood", 3))
            cv.px(gx0 + 6, y, c("wood", 0))
        cv.hline(gx0, gx0 + 7, 28, c("wood", 0))
        # Wrought-iron strap hinges mounting gate leaves to posts
        h_dir = 1 if gx0 == 9 else -1
        hx = gx0 + 6 if h_dir > 0 else gx0 - 3
        for hy in (12, 24):
            cv.hline(hx, hx + 4, hy, c("steel", 2))
            cv.px(hx + 1, hy, c("steel", 5))

    # Overhead rustic arched wooden crossbeam spanning x=7..57, y=1..9 (3/4 top bevel + front face!)
    for x in range(7, 57):
        arch = int(3.2 * (1.0 - ((x - 31.5) / 25.0) ** 2))
        ay = 5 - arch
        cv.px(x, ay, c("wood", 1))
        cv.px(x, ay + 1, c("cedar", 6))  # bright 3/4 top arch surface!
        cv.px(x, ay + 2, c("cedar", 5))
        cv.px(x, ay + 3, c("wood", 4))   # front vertical face of arch
        cv.px(x, ay + 4, c("wood", 3))
        cv.px(x, ay + 5, c("wood", 0))   # bottom arch shadow contour

    # Small diagonal knee brackets under arch corners
    for kx, kd in ((16, 1), (47, -1)):
        for k in range(3):
            cv.px(kx + kd * k, 7 + k, c("cedar", 4))
            cv.px(kx + kd * k, 8 + k, c("wood", 1))

    # Gleaming lucky golden-brass U-shaped horseshoe mounted at arch crown (cx=32, y=1..8)!
    hs_pts = [
        (-3, 2), (-3, 3), (-3, 4), (-3, 5), (-2, 6), (-1, 7), (0, 7), (1, 7), (2, 6),
        (3, 5), (3, 4), (3, 3), (3, 2),
    ]
    # Soft dark drop shadow behind horseshoe
    for dx, dy in hs_pts:
        cv.px(32 + dx + 1, dy + 1, c("wood", 0))
    for dx, dy in hs_pts:
        bright = (dx <= 0 and dy <= 5) or dy == 2
        cv.px(32 + dx, dy, c("yellow", 5 if bright else 4))
        if abs(dx) == 3 and dy in (2, 4):
            cv.px(32 + dx + (-1 if dx > 0 else 1), dy, c("yellow", 3))
    # Horseshoe calk tips at top ends + dark nail dots
    cv.px(28, 2, c("yellow", 5))
    cv.px(36, 2, c("yellow", 5))
    cv.px(29, 4, c("wood", 1))
    cv.px(35, 4, c("wood", 1))
    cv.px(32, 7, c("orange", 4))
    return cv


# ---------------------------------------------------------------------------
# Build, Verify, Publish & Render 3x Preview Sheet
# ---------------------------------------------------------------------------

def render_preview(items: list[dict], out_path: Path, scale: int = 3) -> None:
    cols = 4
    pad = 14
    cell_w = 64 * scale + 28
    cell_h = 64 * scale + 36
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 40, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, it in enumerate(items):
        r, col_i = divmod(idx, cols)
        ox = pad + col_i * cell_w
        oy = pad + r * cell_h
        draw.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(52, 62, 54, 255), outline=(92, 108, 94, 255))
        im_1x = it["canvas"].im
        up = im_1x.resize((im_1x.width * scale, im_1x.height * scale), Image.Resampling.NEAREST)
        px_x = ox + (cell_w - up.width) // 2
        px_y = oy + 8 + (64 * scale - up.height) // 2
        sheet.alpha_composite(up, (px_x, px_y))
        label = f"{it['id'].replace('fm-', '')} ({it['w']}x{it['h']})"
        draw.text((ox + 8, oy + cell_h - 20), label, fill=(235, 240, 232, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    print(f"[w11] Wrote 3x preview -> {out_path} ({sheet.width}x{sheet.height})")


def main() -> None:
    items = [
        {
            "id": "fm-crop-golden-wheat",
            "name": "황금 밀밭 군락",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm", "crop", "wheat", "grain", "harvest"],
            "description": "황금빛으로 익은 밀 이삭이 고개 숙인 밭두둑 군락",
            "canvas": make_golden_wheat(),
        },
        {
            "id": "fm-crop-pumpkin-patch",
            "name": "주황 호박 덩굴밭",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm", "crop", "pumpkin", "vine", "autumn"],
            "description": "탐스러운 주황 호박 4통과 넓은 덩굴잎이 어우러진 밭",
            "canvas": make_pumpkin_patch(),
        },
        {
            "id": "fm-crop-tomato-trellis",
            "name": "방울토마토 지주대 밭",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm", "crop", "tomato", "trellis", "garden"],
            "description": "나무 지주대와 가로대에 매달려 빨갛게 익은 방울토마토 밭",
            "canvas": make_tomato_trellis(),
        },
        {
            "id": "fm-crop-corn-stalks",
            "name": "키 큰 옥수수 밭",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["farm", "crop", "corn", "stalk", "summer"],
            "description": "껍질 사이로 노란 옥수수 알맹이가 드러난 키 큰 옥수수 밭",
            "canvas": make_corn_stalks(),
        },
        {
            "id": "fm-crop-strawberry-rows",
            "name": "딸기 두둑 밭",
            "type": "organic",
            "w": 3,
            "h": 2,
            "tags": ["farm", "crop", "strawberry", "berry", "spring"],
            "description": "하얀 꽃과 빨간 딸기가 짚 멀칭 두둑에 주렁주렁 열린 밭",
            "canvas": make_strawberry_rows(),
        },
        {
            "id": "fm-crop-sunflower-bed",
            "name": "해바라기 꽃밭",
            "type": "organic",
            "w": 3,
            "h": 3,
            "tags": ["farm", "crop", "sunflower", "flower", "summer"],
            "description": "해를 향해 활짝 핀 노란 해바라기 군락 화단",
            "canvas": make_sunflower_bed(),
        },
        {
            "id": "fm-crop-grape-trellis",
            "name": "포도 시렁 퍼걸러",
            "type": "structure",
            "w": 4,
            "h": 3,
            "tags": ["farm", "orchard", "grape", "trellis", "pergola"],
            "description": "보라색 포도송이가 주렁주렁 매달린 목재 아치 퍼걸러 시렁",
            "canvas": make_grape_trellis(),
        },
        {
            "id": "fm-tree-apple-orchard",
            "name": "과수원 사과나무",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["farm", "orchard", "tree", "apple", "fruit"],
            "description": "다층 잎사귀 군락 사이로 빨간 사과가 탐스럽게 열린 과수원 사과나무",
            "canvas": make_apple_orchard_tree(),
        },
        {
            "id": "fm-tree-peach-blossom",
            "name": "과수원 복숭아나무",
            "type": "organic",
            "w": 3,
            "h": 4,
            "urbanClass": "tree-boulevard",
            "tags": ["farm", "orchard", "tree", "peach", "blossom"],
            "description": "분홍 복사꽃과 잘 익은 복숭아가 잎사귀와 어우러진 과수원 복숭아나무",
            "canvas": make_peach_blossom_tree(),
        },
        {
            "id": "fm-prop-scarecrow",
            "name": "허수아비와 까마귀",
            "type": "prop",
            "w": 2,
            "h": 3,
            "tags": ["farm", "prop", "scarecrow", "crow", "field"],
            "description": "밀짚모자와 체크 셔츠·멜빵바지를 입은 웃는 허수아비와 팔에 앉은 까마귀",
            "canvas": make_scarecrow(),
        },
        {
            "id": "fm-prop-beehive-pair",
            "name": "양봉 벌통과 꿀단지",
            "type": "prop",
            "w": 3,
            "h": 2,
            "tags": ["farm", "prop", "beehive", "honey", "apiary"],
            "description": "꿀벌이 날아다니는 파스텔 목재 양봉 벌통 2기와 호박빛 유리 꿀단지",
            "canvas": make_beehive_pair(),
        },
        {
            "id": "fm-prop-sprinkler-rig",
            "name": "황동 관개 스프링클러",
            "type": "prop",
            "w": 2,
            "h": 2,
            "tags": ["farm", "prop", "sprinkler", "water", "irrigation"],
            "description": "물방울이 튀는 석판 위의 황동 회전 노즐 관개 스프링클러",
            "canvas": make_sprinkler_rig(),
        },
        {
            "id": "fm-fence-wood-h",
            "name": "목장 2단 가로 목책 울타리",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["farm", "fence", "wood", "ranch", "horizontal"],
            "description": "원목 기둥과 하얀 페인트 2단 가로목이 조화를 이루는 목장 울타리",
            "canvas": make_fence_wood_h(),
        },
        {
            "id": "fm-fence-wood-gate",
            "name": "말발굽 아치 나무 울타리 문",
            "type": "structure",
            "w": 4,
            "h": 2,
            "tags": ["farm", "fence", "gate", "arch", "horseshoe"],
            "description": "행운의 황동 말발굽 장식이 걸린 목장 아치형 양개 나무 울타리 문",
            "canvas": make_fence_wood_gate(),
        },
    ]

    verify_and_publish("w11", "farm-valley", items)
    render_preview(items, Path("/tmp/preview_w11.png"), scale=3)


if __name__ == "__main__":
    main()
