#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM03 batch fm03_b04.

World: farm_valley / Wave: fm03_ranch_forest_mine_harbor / Batch: fm03_b04
Title: 대목장 승마장·울타리·마차·건초장 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top plane + front elevation,
             warm top-left daylight, material-tinted dark outlines; Class C decal flat & walkable).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ==============================================================================
# 1. fm-w03-rnc-wagon.png — 64x48 (4x3, Class A)
# 목장 천막 덮인 서부 목재 포장마차: Classic spoked-wheel wooden ranch wagon topped with arched cream canvas cover.
# ==============================================================================
def _draw_spoked_wheel(c: Canvas, cx: int, cy: int, r: float, far: bool = False) -> None:
    wd = R["wood"]
    cha = R["cha"]
    flw = R["floorwood"]
    stl = R["steel"]
    kur = R["kuro"]

    # 8 radial wooden spokes first so rim & hub sit cleanly over spoke ends
    spoke_angles = [i * (math.pi / 4.0) for i in range(8)]
    for ang in spoke_angles:
        steps = int(r * 2)
        for s in range(1, steps):
            dist = (s / steps) * (r - 1.2)
            sx = int(round(cx + math.cos(ang) * dist))
            sy = int(round(cy + math.sin(ang) * dist))
            if far:
                c.px(sx, sy, wd[1])
            else:
                upper_left = (math.cos(ang) + math.sin(ang)) < 0.2
                c.px(sx, sy, flw[4] if upper_left else cha[3])

    # Outer iron tire + wooden felloe ring
    ir = int(math.ceil(r + 1))
    for dy in range(-ir, ir + 1):
        for dx in range(-ir, ir + 1):
            d = math.hypot(dx, dy)
            if r - 0.8 <= d <= r + 0.55:
                # Outer iron tire rim
                if far:
                    c.px(cx + dx, cy + dy, kur[1] if dy >= 0 else stl[1])
                else:
                    if dx + dy < -r * 0.45:
                        c.px(cx + dx, cy + dy, stl[4])
                    elif dy > r * 0.5:
                        c.px(cx + dx, cy + dy, kur[0])
                    else:
                        c.px(cx + dx, cy + dy, stl[2])
            elif r - 1.9 <= d < r - 0.8:
                # Inner wooden felloe hoop
                if far:
                    c.px(cx + dx, cy + dy, wd[2] if dx + dy < 0 else wd[1])
                else:
                    if dx + dy < -2:
                        c.px(cx + dx, cy + dy, cha[6])
                    elif dx + dy < 3:
                        c.px(cx + dx, cy + dy, cha[4])
                    else:
                        c.px(cx + dx, cy + dy, wd[2])

    # Central protruding wooden + iron axle hub
    if far:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, wd[1])
        c.px(cx, cy, stl[2])
    else:
        c.rect(cx - 2, cy - 2, cx + 2, cy + 2, wd[1])
        c.rect(cx - 1, cy - 2, cx + 1, cy + 2, cha[4])
        c.rect(cx - 2, cy - 1, cx + 2, cy + 1, cha[4])
        c.px(cx - 1, cy - 1, cha[6])
        c.rect(cx, cy - 1, cx + 1, cy + 1, stl[3])
        c.px(cx, cy, stl[5])
        c.px(cx + 1, cy + 1, kur[1])


def make_rnc_wagon() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sol = R["soil"]
    wd = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    strw = R["straw"]
    yel = R["yellow"]
    aka = R["aka"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow (top-left key light -> slightly offset down-right)
    c.ellipse_fill(35, 43.5, 23.0, 2.8, sol[1])
    c.ellipse_fill(20, 44.5, 8.5, 2.2, sol[0])
    c.ellipse_fill(49, 44.5, 9.5, 2.2, sol[0])
    c.ellipse_fill(35, 43.5, 18.0, 1.8, sol[0])

    # Far-side wheels peeking behind undercarriage for genuine 3/4 spatial depth
    _draw_spoked_wheel(c, 16, 34, 6.4, far=True)
    _draw_spoked_wheel(c, 45, 33, 7.6, far=True)

    # Hitch tongue / drawbar & front doubletree crossbar extending left (x=1..14)
    c.line(2, 36, 15, 34, wd[1])
    c.line(2, 35, 15, 33, cha[5])
    c.line(3, 37, 15, 35, wd[0])
    # Iron hitch ring at tip
    c.px(1, 36, stl[4])
    c.px(1, 37, kur[2])
    c.px(2, 37, stl[3])
    # Doubletree whippletree bar across hitch
    c.vline(8, 32, 38, wd[1])
    c.vline(9, 32, 38, cha[5])
    c.px(9, 35, stl[4])
    c.px(8, 32, stl[4])
    c.px(9, 38, stl[3])

    # Undercarriage axle bolsters & iron leaf-spring reach
    c.rect(16, 33, 52, 35, dwd[2])
    c.hline(17, 51, 34, kur[2])
    c.rect(17, 34, 21, 36, kur[1])
    c.rect(46, 33, 50, 36, kur[1])

    # Driver's front bench seat, angled footboard & hanging brass lantern (x=7..18, y=19..32)
    # Angled footboard
    c.line(7, 29, 11, 32, wd[1])
    c.line(7, 28, 12, 31, flw[4])
    c.line(8, 28, 12, 30, ced[5])
    c.line(10, 31, 14, 31, wd[2])
    # Seat box riser + 3/4 flat top plank seat (4px visible top face y=20..23)
    c.rect(11, 20, 18, 31, wd[1])
    c.rect(12, 21, 17, 23, flw[5])  # sunlit 3/4 seat top
    c.hline(12, 17, 20, ced[5])
    c.hline(12, 17, 24, cha[6])     # crisp front seat edge
    c.rect(12, 25, 17, 30, cha[4])  # front/side seat riser
    c.vline(12, 25, 30, cha[5])
    # Wrought-iron driver armrest
    c.hline(12, 16, 18, stl[4])
    c.vline(12, 18, 21, kur[2])
    c.vline(16, 18, 21, kur[2])

    # Main wooden wagon cargo bed (x=15..59, y=22..34)
    # 3/4 top rim of cargo box + golden hay/crate peek at front opening
    c.rect(15, 22, 59, 34, wd[1])
    c.hline(16, 58, 22, flw[5])
    c.hline(16, 58, 23, cha[6])
    # Side horizontal planks (3 distinct courses with top-left warm lighting)
    for py, c_hi, c_mid, c_sh in [
        (24, cha[5], cha[4], wd[3]),
        (27, cha[5], flw[3], wd[3]),
        (30, cha[4], cha[3], wd[2]),
    ]:
        c.hline(16, 48, py, c_hi)
        c.hline(49, 58, py, c_mid)
        c.hline(16, 50, py + 1, c_mid)
        c.hline(51, 58, py + 1, c_sh)
        c.hline(16, 58, py + 2, wd[1])
    c.hline(15, 59, 33, kur[1])
    c.hline(16, 58, 34, dwd[0])

    # External vertical oak stake ribs + iron bolt heads
    for rx in (18, 27, 37, 46, 55):
        c.vline(rx, 22, 33, flw[4] if rx < 48 else cha[4])
        c.vline(rx + 1, 22, 33, wd[2])
        c.px(rx, 25, stl[5])
        c.px(rx, 29, stl[4])
        c.px(rx, 32, stl[3])

    # Side wooden tool chuck-box bolted mid-bed (x=29..35, y=26..31)
    c.rect(29, 26, 35, 31, wd[1])
    c.hline(30, 34, 26, ced[5])     # 3/4 box lid top
    c.hline(30, 34, 27, flw[4])
    c.rect(30, 28, 34, 30, cha[3])
    c.px(32, 28, yel[4])            # brass latch

    # Small glowing brass ranch lantern hanging near front corner (x=13..15, y=24..29)
    c.px(14, 24, kur[2])
    c.hline(13, 15, 25, kur[2])
    c.rect(13, 26, 15, 28, aka[5])
    c.px(14, 26, yel[5])
    c.px(14, 27, yel[4])
    c.hline(13, 15, 29, kur[1])

    # Arched Cream Canvas Cover / Bonnet (x=15..60, y=3..22)
    # 5 structural hickory bow ribs at x = 18, 28, 38, 48, 57
    bow_xs = {18, 28, 38, 48, 57}
    for x in range(15, 61):
        # Rounded front & rear bonnet profile + gentle catenary dip between bows
        if x < 18:
            top_y = 5 + (18 - x)
        elif x > 56:
            top_y = 4 + (x - 56) * 2
        else:
            dist_bow = min(abs(x - bx) for bx in bow_xs)
            top_y = 3 if dist_bow <= 1 else 4

        bot_y = 22 if x < 59 else 21
        is_bow = x in bow_xs
        after_bow = (x - 1) in bow_xs

        for y in range(top_y, bot_y + 1):
            # Outline along upper contour & ends
            if y == top_y:
                c.px(x, y, crm[1] if x < 48 else crm[0])
                continue
            if x == 60 or (x == 59 and y <= top_y + 2):
                c.px(x, y, crm[0])
                continue

            # Front hood opening recession on left (x=15..20, y=7..21) showing 3/4 depth inside bonnet!
            if x <= 20 and y >= top_y + 2:
                # Outer rolled canvas lip is 2px thick on left arch
                arch_dx = x - 15
                if arch_dx >= 2 and y >= top_y + 3:
                    # Shaded wagon interior + packed golden hay & oak barrel inside!
                    if y >= 17 and x <= 18:
                        c.px(x, y, yel[4] if (x + y) % 2 == 0 else cha[5])
                    elif y >= 15:
                        c.px(x, y, yel[2] if (x + y) % 2 == 0 else cha[3])
                    elif y >= 11:
                        c.px(x, y, dwd[2])
                    else:
                        c.px(x, y, dwd[1])
                    continue

            # 3/4 Top Sunlit Barrel Crown (y <= 13) vs Vertical Side Curtain (y >= 14)
            rel_y = y - top_y
            right_shade = 1 if x >= 52 else 0

            if rel_y <= 2:
                col = wht[6] if (x < 42 and not right_shade) else crm[6]
            elif rel_y <= 5:
                col = crm[6] if not right_shade else crm[5]
            elif rel_y <= 8:
                col = crm[5] if not right_shade else kin[4]
            elif y <= 14:
                col = kin[4] if not right_shade else crm[3]
            elif y <= 18:
                col = crm[3] if not right_shade else kin[2]
            elif y <= 20:
                col = strw[4] if ((x + y) % 3 != 0 and not right_shade) else crm[2]
            else:
                col = crm[1] if (x % 3 == 0) else crm[2]

            # Subtle rib tension crease & highlight along the 5 hickory bows
            if is_bow and top_y < y < 21:
                if rel_y <= 6:
                    col = wht[6]
                elif y <= 15:
                    col = crm[5]
                else:
                    col = crm[4]
            elif after_bow and top_y + 1 < y < 21 and x < 56:
                if rel_y <= 6:
                    col = crm[4]
                elif y <= 16:
                    col = kin[2]
                else:
                    col = crm[1]

            c.px(x, y, col)

    # Stitched canvas patch on upper-right side for lived-in ranch charm (x=41..45, y=10..14)
    c.rect(41, 10, 45, 14, strw[4])
    c.rect(42, 11, 44, 13, kin[4])
    for sx in (41, 43, 45):
        c.px(sx, 10, strw[2])
        c.px(sx, 14, strw[2])

    # Bottom canvas tie-down grommets & rope lashings to wagon box (y=21..23)
    for gx in range(20, 58, 5):
        c.px(gx, 21, kur[2])
        c.px(gx, 22, strw[5])
        c.px(gx, 23, yel[3])

    # Near-side spoked wooden wheels (foreground layer)
    _draw_spoked_wheel(c, 19, 37, 7.2, far=False)
    _draw_spoked_wheel(c, 48, 36, 8.4, far=False)

    return c


# ==============================================================================
# 2. fm-w03-rnc-gate.png — 64x48 (4x3, Class A)
# 대목장 통나무 아치 대형 목장문: Tall rustic timber ranch entrance archway hung with carved wooden horseshoe sign.
# ==============================================================================
def _draw_stone_plinth(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    stn = R["stone"]
    flg = R["flagstone"]
    # 4px visible 3/4 stone cap ledge (y0..y0+3)
    c.rect(x0, y0, x1, y1, stn[0])
    c.hline(x0 + 1, x1 - 1, y0, stn[2])
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + 2, stn[5])
    c.hline(x0 + 1, x1 - 2, y0 + 1, stn[6])
    c.hline(x0 + 1, x1 - 1, y0 + 3, stn[4])
    # Front masonry dressed river stones (y0+4..y1-1)
    c.rect(x0 + 1, y0 + 4, x1 - 1, y1 - 1, stn[3])
    mid_x = (x0 + x1) // 2
    mid_y = y0 + 6
    c.hline(x0 + 1, x1 - 1, mid_y, stn[1])
    c.vline(mid_x - 1, y0 + 4, mid_y, stn[1])
    c.vline(mid_x + 2, mid_y, y1 - 1, stn[1])
    c.rect(x0 + 2, y0 + 4, mid_x - 2, mid_y - 1, stn[4])
    c.px(x0 + 2, y0 + 4, stn[5])
    c.rect(mid_x, y0 + 4, x1 - 2, mid_y - 1, flg[3])
    c.rect(x0 + 2, mid_y + 1, mid_x + 1, y1 - 2, flg[3])
    c.px(x0 + 2, mid_y + 1, stn[4])
    c.rect(mid_x + 3, mid_y + 1, x1 - 2, y1 - 2, stn[2])


def make_rnc_gate() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sol = R["soil"]
    ear = R["earth"]
    stn = R["stone"]
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadows under wing fences & main stone plinths
    c.rect(1, 43, 22, 45, sol[1])
    c.rect(2, 43, 21, 44, sol[0])
    c.rect(41, 43, 62, 45, sol[1])
    c.rect(42, 43, 61, 44, sol[0])

    # Walkable flat threshold stepping cobblestones between archway pillars (x=22..41, y=40..44)
    for cx, cy, rx, ry, c_hi, c_lo in [
        (25, 42, 2.6, 1.4, stn[4], stn[2]),
        (31, 43, 2.8, 1.4, ear[3], ear[1]),
        (37, 42, 2.6, 1.4, stn[4], stn[2]),
    ]:
        c.ellipse_fill(cx, cy, rx, ry, c_lo)
        c.ellipse_fill(cx - 0.4, cy - 0.3, rx - 0.7, ry - 0.5, c_hi)

    # Flanking split-rail ranch fence wings (left x=1..12, right x=51..62)
    for rail_y in (28, 35):
        for x0, x1 in ((1, 13), (50, 62)):
            c.hline(x0, x1, rail_y, wd[1])
            c.hline(x0, x1, rail_y + 1, ced[5])  # 3/4 top face
            c.hline(x0, x1, rail_y + 2, flw[4])
            c.hline(x0, x1, rail_y + 3, wd[3])   # front face
            c.hline(x0, x1, rail_y + 4, wd[1])

    # Outer fence end-posts (x=2..5, x=58..61, y=24..43) with 3px 3/4 end-grain top
    for px0 in (2, 58):
        c.rect(px0, 24, px0 + 3, 43, wd[1])
        c.rect(px0 + 1, 25, px0 + 2, 26, ced[6])  # 3/4 flat cut top
        c.hline(px0 + 1, px0 + 2, 27, flw[4])
        c.vline(px0 + 1, 28, 42, ced[4])
        c.vline(px0 + 2, 28, 42, wd[3])

    # Short latched half-gate leaves tucked beside main pillars (leaving clear central gateway x=25..38)
    for gx0, gx1, hinge_left in ((20, 24, True), (39, 43, False)):
        for gy in (29, 36):
            c.hline(gx0, gx1, gy, wd[1])
            c.hline(gx0, gx1, gy + 1, flw[4])
            c.hline(gx0, gx1, gy + 2, wd[3])
            c.hline(gx0, gx1, gy + 3, wd[1])
        stile_x = gx1 - 1 if hinge_left else gx0 + 1
        c.rect(stile_x, 27, stile_x + 1, 41, wd[1])
        c.px(stile_x, 27, ced[5])
        c.vline(stile_x, 28, 40, cha[5])
        # Iron hinge straps
        hx = gx0 if hinge_left else gx1
        c.hline(hx, hx + (1 if hinge_left else -1), 30, stl[4])
        c.hline(hx, hx + (1 if hinge_left else -1), 37, stl[4])

    # Diagonal timber knee braces under main header (x=19..25 and x=38..44, y=10..16)
    for i in range(7):
        # Left brace
        c.px(19 + i, 16 - i, ced[4])
        c.px(19 + i, 17 - i, wd[3])
        c.px(20 + i, 17 - i, wd[1])
        # Right brace
        c.px(44 - i, 16 - i, flw[3])
        c.px(44 - i, 17 - i, wd[2])
        c.px(43 - i, 17 - i, wd[1])

    # Tall Peeled-Cedar Main Archway Columns (x=13..19 and x=44..50, y=7..35)
    for px0 in (13, 44):
        c.rect(px0, 7, px0 + 6, 35, wd[1])
        # Eave shadow right under main lintel (y=10..11)
        for y in range(10, 35):
            if y <= 11:
                c.hline(px0 + 1, px0 + 5, y, dwd[1])
            else:
                c.px(px0 + 1, y, ced[5])
                c.px(px0 + 2, y, ced[4])
                c.px(px0 + 3, y, flw[3])
                c.px(px0 + 4, y, wd[4])
                c.px(px0 + 5, y, wd[2])
        # Woodgrain knots
        c.px(px0 + 2, 18, wd[3])
        c.px(px0 + 3, 19, wd[2])
        c.px(px0 + 4, 27, wd[1])
        # Iron anchor strap near base
        c.hline(px0, px0 + 6, 33, kur[1])
        c.hline(px0 + 1, px0 + 5, 32, stl[3])
        c.px(px0 + 2, 32, stl[5])
        c.px(px0 + 4, 32, stl[4])

    # Heavy 3/4 River-Stone Plinth Bases (x=11..21 and x=42..52, y=34..44)
    _draw_stone_plinth(c, 11, 34, 21, 44)
    _draw_stone_plinth(c, 42, 34, 52, 44)

    # Massive Overhead Double-Log Ranch Header Beam (x=5..58, y=2..10)
    # 5px deep sunlit 3/4 cylindrical top plane (y=2..6) + 4px shaded front face (y=7..10)
    c.rect(6, 2, 57, 10, wd[1])
    c.hline(7, 56, 3, ced[6])
    c.hline(6, 57, 4, ced[5])
    c.hline(6, 57, 5, flw[5])
    c.hline(6, 57, 6, cha[6])       # crisp front-top highlight ridge
    c.hline(6, 57, 7, flw[3])
    c.hline(6, 57, 8, wd[3])
    c.hline(6, 57, 9, wd[2])
    c.hline(7, 56, 10, dwd[1])
    # Left 3/4 cut-log end-grain cap at x=5..7
    c.rect(5, 3, 7, 9, wd[1])
    c.rect(5, 4, 6, 8, ced[5])
    c.px(6, 6, cha[4])
    # Right log end rounding
    c.vline(58, 4, 8, wd[1])
    c.vline(57, 4, 8, wd[2])
    # Woodgrain streaks across top plane
    for gx in (11, 23, 33, 47):
        c.hline(gx, gx + 4, 4, flw[4])
        c.hline(gx + 2, gx + 6, 7, wd[4])

    # Wrought-iron lashing collars clamping header over pillars (x=13..19 and x=44..50)
    for cx0 in (13, 44):
        for ix in (cx0 + 1, cx0 + 5):
            c.vline(ix, 2, 10, kur[1])
            c.vline(ix, 3, 6, stl[4])
            c.px(ix, 4, stl[6])
            c.px(ix, 8, stl[3])

    # Hanging Carved Oak Signboard + Lucky Iron/Gold Horseshoe (x=22..41, y=10..23)
    # Twin iron hanging chains
    for chx in (25, 38):
        c.vline(chx, 10, 12, kur[1])
        c.px(chx, 11, stl[5])

    # Plaque with 2px 3/4 top wood rim (y=12..13) + carved dark face (y=14..22)
    c.rect(22, 12, 41, 23, wd[0])
    c.hline(23, 40, 12, ced[5])     # 3/4 top rim
    c.hline(23, 40, 13, cha[6])     # front top bevel
    c.rect(23, 14, 40, 22, cha[4])  # carved oak border
    c.rect(24, 15, 39, 21, dwd[1])  # dark stained recessed sign face
    c.hline(24, 39, 15, dwd[0])

    # Upward U-shaped lucky horseshoe emblem centered at x=28..35, y=15..20
    # Left & right arms of U + bottom curve
    c.vline(28, 15, 19, stl[5])
    c.vline(29, 15, 19, yel[4])
    c.vline(34, 15, 19, yel[4])
    c.vline(35, 15, 19, stl[4])
    c.hline(29, 34, 20, yel[5])
    c.hline(30, 33, 19, stl[5])
    c.px(28, 15, yel[5])
    c.px(35, 15, yel[5])
    # Tiny golden ranch stars flanking the horseshoe
    c.px(26, 18, yel[4])
    c.px(37, 18, yel[4])

    return c


# ==============================================================================
# 3. fm-w03-rnc-jump.png — 64x32 (4x2, Class A)
# 승마 훈련장 줄무늬 장애물 허들: Painted red-and-white striped wooden equestrian jumping fence between flower standards.
# ==============================================================================
def _draw_flower_standard(c: Canvas, post_x: int, box_x0: int, box_x1: int) -> None:
    wht = R["white"]
    crm = R["cream"]
    cha = R["cha"]
    wd = R["wood"]
    sol = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    stl = R["steel"]

    # Tall white painted timber jump standard post (post_x..post_x+5, y=2..27)
    c.rect(post_x, 2, post_x + 5, 27, crm[1])
    # 4px 3/4 pyramid/bevel post cap (y=2..5)
    c.hline(post_x + 1, post_x + 4, 2, wht[6])
    c.rect(post_x + 1, 3, post_x + 4, 4, wht[5])
    c.px(post_x + 1, 3, wht[6])
    c.hline(post_x + 1, post_x + 4, 5, crm[4])
    # Front upright shaft + keyhole pin track
    c.rect(post_x + 1, 6, post_x + 4, 18, wht[5])
    c.vline(post_x + 4, 6, 18, crm[3])
    for py in (8, 11, 14, 17):
        c.px(post_x + 2, py, stl[2])

    # Lush overflowing arena flower clusters (y=13..19)
    for fx in range(box_x0 + 1, box_x1):
        top_f = 13 + ((fx * 3) % 3)
        for fy in range(top_f, 20):
            if fy == top_f:
                c.px(fx, fy, grn[4] if (fx % 2 == 0) else fol[4])
            elif (fx + fy) % 3 == 0:
                c.px(fx, fy, fol[2])
            else:
                c.px(fx, fy, grn[3] if fx < (box_x0 + box_x1) // 2 else fol[3])

    # Crisp blossom clusters (2-3px flowers: red, pink, sunny yellow)
    blooms = [
        (box_x0 + 2, 15, red[4], red[5]),
        (box_x0 + 5, 14, yel[4], yel[5]),
        (box_x0 + 8, 16, pnk[4], pnk[5]),
        (box_x0 + 10, 14, red[3], red[5]),
        (box_x0 + 4, 17, pnk[3], pnk[5]),
    ]
    for bx, by, c_main, c_hi in blooms:
        if box_x0 + 1 <= bx <= box_x1 - 2:
            c.px(bx, by, c_hi)
            c.px(bx + 1, by, c_main)
            c.px(bx, by + 1, c_main)

    # 3/4 White & Cedar Arena Planter Box (box_x0..box_x1, y=18..28)
    c.rect(box_x0, 18, box_x1, 28, crm[0])
    # 3px visible 3/4 planter rim + dark soil glimpse
    c.hline(box_x0 + 1, box_x1 - 1, 18, sol[1])
    c.hline(box_x0 + 1, box_x1 - 1, 19, wht[6])
    c.hline(box_x0 + 1, box_x1 - 1, 20, crm[4])
    # Paneled front elevation (y=21..27) with warm cedar corner posts
    c.rect(box_x0 + 1, 21, box_x1 - 1, 27, wht[5])
    c.hline(box_x0 + 1, box_x1 - 1, 27, crm[3])
    c.vline(box_x0 + 1, 20, 27, cha[5])
    c.vline(box_x1 - 1, 20, 27, cha[4])
    c.rect(box_x0 + 3, 22, box_x1 - 3, 26, crm[4])
    c.rect(box_x0 + 4, 23, box_x1 - 4, 25, wht[5])
    c.hline(box_x0, box_x1, 28, wd[1])


def make_rnc_jump() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    sol = R["soil"]
    wht = R["white"]
    crm = R["cream"]
    red = R["red"]
    mpl = R["maple"]
    fol = R["foliage"]
    grn = R["green"]
    stl = R["steel"]
    kur = R["kuro"]
    wd = R["wood"]

    # Ground contact shadows
    c.rect(2, 28, 16, 30, sol[0])
    c.rect(14, 28, 50, 29, sol[1])
    c.rect(15, 28, 49, 28, sol[0])
    c.rect(48, 28, 62, 30, sol[0])

    # Low trimmed brush ground-line filler box under lower jump rail (x=14..49, y=21..28)
    for x in range(15, 49):
        ht = 21 + ((x * 5) % 2)
        for y in range(ht, 25):
            if y == ht:
                c.px(x, y, grn[4] if (x % 3 != 0) else fol[5])
            elif (x + y) % 3 == 0:
                c.px(x, y, fol[1])
            else:
                c.px(x, y, fol[3] if (x % 2 == 0) else grn[2])

    c.rect(14, 25, 49, 28, crm[0])
    c.hline(15, 48, 25, wht[5])     # 3/4 ground box top lip
    c.hline(15, 48, 26, crm[4])     # front face
    c.hline(15, 48, 27, crm[2])
    c.hline(14, 49, 28, wd[1])

    # Two Horizontal Red-and-White Striped Jumping Poles (x=13..50, upper y=6..10, lower y=14..18)
    for pole_idx, py in enumerate((6, 14)):
        # Wrought-iron jump cups bolted to inner standards
        for cup_x in (13, 50):
            c.rect(cup_x, py + 2, cup_x, py + 5, kur[2])
            c.px(cup_x, py + 4, stl[5])

        for x in range(13, 51):
            for dy in range(5):
                stripe = ((x - 13 + (dy // 2) + pole_idx * 3) // 5) % 2
                if stripe == 0:
                    # Arena Red stripe (3/4 cylindrical top + shaded front)
                    if dy == 0:
                        col = mpl[1]
                    elif dy == 1:
                        col = red[5]
                    elif dy == 2:
                        col = red[4]
                    elif dy == 3:
                        col = red[2]
                    else:
                        col = mpl[0]
                else:
                    # Crisp Arena White stripe
                    if dy == 0:
                        col = crm[1]
                    elif dy == 1:
                        col = wht[6]
                    elif dy == 2:
                        col = wht[5]
                    elif dy == 3:
                        col = crm[3]
                    else:
                        col = crm[0]
                c.px(x, py + dy, col)

    # Left & Right Wing Standards with Overflowing Flower Planter Boxes
    _draw_flower_standard(c, post_x=7, box_x0=2, box_x1=14)
    _draw_flower_standard(c, post_x=51, box_x0=49, box_x1=61)

    return c


# ==============================================================================
# 4. fm-w03-rnc-post.png — 48x32 (3x2, Class A)
# 목장 말 매어두는 통나무 히칭 포스트: Sturdy bark-peeled hitching rail post with tied leather reins and water pail.
# ==============================================================================
def make_rnc_post() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    wht = R["white"]

    # Ground contact shadows under posts & water pail
    c.ellipse_fill(10, 28, 5.2, 2.0, sol[0])
    c.ellipse_fill(30, 28.5, 6.0, 2.2, sol[0])
    c.ellipse_fill(39, 28, 5.2, 2.0, sol[0])
    c.hline(12, 36, 28, sol[1])

    # Two sturdy bark-peeled upright cedar posts (x=6..12 and x=35..41, y=4..28)
    for px0 in (6, 35):
        c.rect(px0, 4, px0 + 6, 28, wd[1])
        # 4px 3/4 oval cut-log end-grain top (y=4..7)
        c.hline(px0 + 1, px0 + 5, 4, wd[2])
        c.rect(px0 + 1, 5, px0 + 5, 6, ced[6])
        c.hline(px0 + 1, px0 + 5, 7, ced[4])
        c.px(px0 + 3, 5, cha[4])  # heartwood pith
        # Cylindrical vertical peeled timber shaft (y=8..27)
        for y in range(8, 28):
            if y == 14:
                # Shadow cast directly under horizontal rail
                c.hline(px0 + 1, px0 + 5, y, wd[1])
            else:
                c.px(px0 + 1, y, ced[5])
                c.px(px0 + 2, y, ced[4])
                c.px(px0 + 3, y, flw[3])
                c.px(px0 + 4, y, wd[4])
                c.px(px0 + 5, y, wd[2])
        # Bark knot detail
        c.px(px0 + 2, 20, wd[3])
        c.px(px0 + 3, 21, wd[2])

    # Iron hitching ring on outer left post (x=4..5, y=16..18)
    c.px(5, 16, stl[5])
    c.px(4, 17, stl[4])
    c.px(5, 18, kur[2])

    # Horizontal Peeled-Log Hitching Rail (x=2..45, y=8..13)
    c.rect(2, 8, 45, 13, wd[1])
    c.hline(3, 44, 9, ced[6])       # sunlit 3/4 top cylinder crown
    c.hline(3, 44, 10, ced[5])
    c.hline(3, 44, 11, flw[4])      # front-top transition
    c.hline(3, 44, 12, wd[3])       # shaded front face
    c.hline(3, 44, 13, wd[1])       # bottom contour
    # Left 3/4 cut-log end cap at x=2..3
    c.vline(2, 9, 12, wd[2])
    c.vline(3, 9, 12, ced[5])
    c.px(3, 10, cha[4])

    # Crossed rawhide lashings binding rail to both upright posts
    for lx in (7, 36):
        c.line(lx, 8, lx + 4, 13, dwd[2])
        c.line(lx + 4, 8, lx, 13, cha[4])
        c.px(lx + 2, 10, cha[6])

    # Tied Saddle-Leather Reins wrapped around mid-rail & draping naturally (x=16..23, y=8..25)
    for wx in (17, 19, 21):
        c.vline(wx, 8, 13, cha[5] if wx != 21 else cha[4])
        c.vline(wx + 1, 8, 13, dwd[2])
    # Knot + brass cinch ring below rail
    c.rect(18, 13, 21, 15, cha[3])
    c.px(19, 14, yel[5])
    c.px(20, 14, yel[3])
    # Twin draping leather rein straps
    rein_left = [(18, 16), (17, 17), (17, 18), (17, 19), (16, 20), (16, 21), (16, 22), (17, 23), (18, 24)]
    rein_right = [(20, 16), (21, 17), (21, 18), (21, 19), (21, 20), (22, 21), (22, 22), (22, 23), (21, 24), (20, 25)]
    for rx, ry in rein_left:
        c.px(rx, ry, cha[5])
        c.px(rx + 1, ry, dwd[1])
    for rx, ry in rein_right:
        c.px(rx, ry, cha[4])
        c.px(rx + 1, ry, dwd[1])

    # Brimming Ranch Water Pail Sitting on Ground (x=25..35, y=16..28)
    # Tapered wooden-stave & iron-hooped bucket body (y=20..28)
    for y in range(20, 29):
        inset = 1 if y >= 25 else 0
        lx = 25 + inset
        rx = 35 - inset
        c.px(lx, y, wd[0])
        c.px(rx, y, wd[0])
        if y == 28:
            c.hline(lx + 1, rx - 1, y, wd[0])
        elif y in (22, 26):
            # Galvanized iron barrel hoops
            c.hline(lx + 1, rx - 1, y, stl[3])
            c.px(lx + 1, y, stl[5])
            c.px(lx + 2, y, stl[6])
            c.px(rx - 1, y, kur[2])
        else:
            for x in range(lx + 1, rx):
                if x <= lx + 2:
                    c.px(x, y, cha[6])
                elif x <= lx + 5:
                    c.px(x, y, cha[4])
                elif x == lx + 6:
                    c.px(x, y, wd[2])  # stave seam
                else:
                    c.px(x, y, cha[3] if x < rx - 1 else wd[2])

    # 5px Deep 3/4 Elliptical Open Rim Brimming with Clear Blue Spring Water (x=25..35, y=16..20)
    c.hline(27, 33, 16, stl[2])
    c.hline(26, 34, 17, stl[4])
    c.hline(25, 35, 18, stl[3])
    c.hline(25, 35, 19, stl[5])
    c.hline(26, 34, 20, stl[6])
    c.px(25, 18, stl[6])
    c.px(35, 18, kur[2])
    # Sparkling spring water fill inside rim
    c.hline(27, 33, 17, gls[2])
    c.hline(26, 34, 18, gls[4])
    c.hline(27, 33, 19, gls[5])
    c.hline(28, 30, 18, gls[6])
    c.px(28, 18, wht[6])
    # Wire bail handle resting over right side of bucket
    c.px(35, 19, stl[5])
    c.px(36, 20, stl[5])
    c.px(36, 21, stl[4])
    c.px(35, 22, stl[3])

    return c


# ==============================================================================
# 5. fm-w03-rnc-shed.png — 64x48 (4x3, Class A)
# 목초지 간이 지붕 건초 보관 헛간: Open-sided timber lean-to hay shelter stacked tightly with round golden bales.
# ==============================================================================
def _draw_round_hay_bale(c: Canvas, cx: int, cy: int, r: int, top_depth: int = 4, eave_shaded: bool = False) -> None:
    yel = R["yellow"]
    cha = R["cha"]
    strw = R["straw"]
    org = R["orange"]
    wd = R["wood"]

    # 1) 3/4 Cylindrical Barrel Top receding up-back by top_depth pixels
    for dy_off in range(top_depth, 0, -1):
        by = cy - dy_off
        for dx in range(-r, r + 1):
            for dy in range(-r, 1):
                d = math.hypot(dx, dy * 1.15)
                if d <= r + 0.3:
                    x = cx + dx
                    y = by + dy
                    if d >= r - 0.7:
                        col = wd[1] if eave_shaded else yel[0]
                    elif eave_shaded and dy_off >= top_depth - 1:
                        col = yel[1] if (x + y) % 2 == 0 else cha[3]
                    elif dx < -1:
                        col = yel[5] if (x + dy_off) % 3 != 0 else yel[4]
                    elif dx <= 2:
                        col = yel[4] if (x + y) % 2 == 0 else cha[6]
                    else:
                        col = yel[3] if (x + y) % 2 == 0 else cha[5]
                    # Twine wrap straps across barrel top
                    if dx in (-3, 3) and d < r - 0.7:
                        col = strw[5] if dx < 0 else strw[3]
                    c.px(x, y, col)

    # 2) Circular Spiral-Wound Front Hay Bale Face centered at (cx, cy)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d = math.hypot(dx, dy)
            if d <= r + 0.35:
                x = cx + dx
                y = cy + dy
                if d >= r - 0.75:
                    col = wd[2] if (dx + dy > 0) else yel[1]
                elif d <= 1.3:
                    col = cha[3]  # tight spiral center core
                elif int(round(d)) in (2, 4):
                    # Concentric rolled hay spiral rings
                    if dx + dy < -1 and not eave_shaded:
                        col = yel[4]
                    elif dx + dy > 2:
                        col = cha[4]
                    else:
                        col = org[4] if (dx + dy) % 2 == 0 else yel[3]
                else:
                    if dx + dy < -2 and not eave_shaded:
                        col = yel[5] if (x + y) % 3 != 0 else cha[7]
                    elif dx + dy < 2:
                        col = yel[3] if (x + y) % 2 == 0 else cha[6]
                    else:
                        col = yel[2] if (x + y) % 2 == 0 else cha[4]
                c.px(x, y, col)


def make_rnc_shed() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sol = R["soil"]
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    mos = R["moss"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(5, 44, 59, 46, sol[1])
    c.rect(6, 44, 58, 45, sol[0])

    # Deep shaded open-shelter interior backdrop & rear slatted wall (x=7..56, y=18..40)
    c.rect(7, 18, 56, 40, dwd[1])
    for sy in range(21, 39, 4):
        c.hline(8, 55, sy, dwd[0])
        c.hline(8, 55, sy + 1, dwd[2])
    # Side corral rails visible on left & right walls
    for ry in (25, 33):
        c.rect(6, ry, 10, ry + 2, wd[2])
        c.rect(53, ry, 57, ry + 2, wd[2])

    # Raised Wooden Slatted Hay Pallet Floor (x=6..57, y=39..44)
    c.rect(6, 39, 57, 44, wd[1])
    c.hline(7, 56, 39, flw[4])      # 3/4 pallet deck top
    c.hline(7, 56, 40, flw[5])
    for sx in range(10, 55, 5):
        c.px(sx, 40, wd[2])         # pallet slat gaps
    c.hline(7, 56, 41, cha[5])      # front pallet edge
    c.hline(7, 56, 42, wd[3])       # front skid beam
    c.hline(7, 56, 43, dwd[1])
    for sk_x in (9, 24, 39, 53):
        c.rect(sk_x, 42, sk_x + 2, 44, wd[2])

    # Tightly Stacked Golden Round Hay Bales inside the open bay!
    # Bottom tier (3 round bales)
    _draw_round_hay_bale(c, 16, 34, r=6, top_depth=4, eave_shaded=False)
    _draw_round_hay_bale(c, 31, 34, r=6, top_depth=4, eave_shaded=False)
    _draw_round_hay_bale(c, 46, 34, r=6, top_depth=4, eave_shaded=False)
    # Upper tier nestled cleanly in the valleys (2 round bales)
    _draw_round_hay_bale(c, 24, 25, r=6, top_depth=3, eave_shaded=True)
    _draw_round_hay_bale(c, 39, 25, r=6, top_depth=3, eave_shaded=True)

    # Loose golden straw wisps spilling naturally onto front pallet
    for wx, wy, wcol in [
        (13, 41, yel[4]), (14, 42, yel[5]), (22, 40, strw[4]), (23, 41, yel[4]),
        (30, 41, yel[5]), (35, 40, yel[3]), (44, 41, yel[4]), (48, 42, strw[4]),
    ]:
        c.px(wx, wy, wcol)

    # Front Open-Bay Heavy Timber Posts & Diagonal Knee Braces (x=5..8 and x=55..58, y=18..44)
    for i in range(6):
        # Left knee brace
        c.px(9 + i, 23 - i, ced[4])
        c.px(9 + i, 24 - i, wd[2])
        # Right knee brace
        c.px(54 - i, 23 - i, flw[3])
        c.px(54 - i, 24 - i, wd[1])

    for px0 in (5, 55):
        c.rect(px0, 18, px0 + 3, 44, wd[0])
        for y in range(19, 44):
            if y <= 20:
                c.hline(px0 + 1, px0 + 2, y, dwd[0])  # eave shadow
            else:
                c.px(px0 + 1, y, ced[4] if px0 == 5 else flw[3])
                c.px(px0 + 2, y, wd[3] if px0 == 5 else wd[2])
        c.px(px0 + 1, 22, stl[4])  # iron timber bolt

    # Broad 3/4 Sloped Cedar-Plank & Shingle Lean-To Roof (x=2..61, y=2..18)
    # 14px deep visible 3/4 roof plane (y=2..15) + 3px front fascia & rafter tails (y=16..18)
    c.rect(2, 2, 61, 18, wd[1])
    # Sunlit timber ridge cap (y=3..4)
    c.hline(3, 60, 3, ced[6])
    c.hline(3, 60, 4, ced[5])

    # 3 overlapping horizontal cedar shingle courses (y=5..8, y=9..12, y=13..15)
    courses = [(5, 8, 0), (9, 12, 3), (13, 15, 1)]
    for y0, y1, stag in courses:
        for y in range(y0, y1 + 1):
            for x in range(3, 61):
                if y == y1:
                    col = wd[2] if (x % 5 != 0) else wd[1]  # shingle course butt line
                elif (x + stag) % 7 == 0:
                    col = wd[2]                              # vertical shingle joint seam
                else:
                    # Warm top-left daylight gradient across roof plane
                    if x + (y - 5) * 2 < 36:
                        col = ced[5] if y == y0 else flw[4]
                    elif x + (y - 5) * 2 < 58:
                        col = flw[4] if y == y0 else flw[3]
                    else:
                        col = flw[3] if y == y0 else wd[3]
                c.px(x, y, col)

    # Cozy pasture moss accents on upper-left weathered cedar shakes
    for mx, my, mcol in [
        (6, 6, mos[4]), (7, 6, mos[3]), (8, 7, mos[3]), (5, 7, mos[2]),
        (12, 10, mos[3]), (13, 10, mos[4]), (52, 13, mos[2]), (53, 14, mos[3]),
    ]:
        c.px(mx, my, mcol)

    # Front fascia eave beam + 7 protruding rafter tails (y=16..18) + 2px eave shadow
    c.hline(3, 60, 16, cha[5])
    c.hline(3, 60, 17, wd[3])
    c.hline(3, 60, 18, dwd[1])
    for rtx in (6, 15, 24, 32, 40, 49, 57):
        c.rect(rtx, 16, rtx + 2, 18, wd[1])
        c.px(rtx + 1, 17, ced[5])
        c.px(rtx + 1, 18, cha[4])
    c.hline(9, 54, 19, dwd[0])

    return c


# ==============================================================================
# 6. fm-w03-rnc-bell.png — 16x32 (1x2, Class A)
# 목장 식사 시간 알리는 철제 트라이앵글: Weathered wooden post hanging a classic iron ranch dinner triangle and striker.
# ==============================================================================
def make_rnc_bell() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    sol = R["soil"]
    stn = R["stone"]
    wd = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]

    # Ground contact shadow + small river-stone wedge at base
    c.rect(1, 28, 13, 30, sol[1])
    c.rect(2, 28, 11, 29, sol[0])
    c.rect(1, 26, 3, 29, stn[1])
    c.px(2, 26, stn[5])
    c.px(2, 27, stn[3])

    # Weathered upright square timber post (x=3..6, y=3..29) with 3px 3/4 flat top cap
    c.rect(3, 3, 6, 29, wd[1])
    c.rect(4, 3, 5, 4, ced[6])      # 3/4 post top cap
    c.hline(4, 5, 5, flw[4])
    for y in range(6, 29):
        c.px(4, y, ced[4] if (y % 5 != 0) else ced[5])
        c.px(5, y, wd[3] if (y % 4 != 0) else wd[4])

    # Horizontal cantilevered gallows arm (x=3..14, y=4..7) + diagonal gusset brace
    c.rect(3, 4, 14, 7, wd[1])
    c.hline(4, 13, 4, ced[6])       # 2px 3/4 top face
    c.hline(4, 13, 5, flw[4])
    c.hline(6, 13, 6, wd[3])        # front face
    c.px(14, 5, ced[4])
    c.px(7, 8, ced[4])
    c.px(8, 8, wd[3])
    c.px(7, 9, wd[3])
    c.px(7, 10, wd[1])

    # Iron eye-hook & rawhide hanging loop at x=11, y=7..9
    c.px(11, 7, stl[4])
    c.px(11, 8, cha[5])
    c.px(11, 9, cha[3])

    # Classic Wrought-Iron Ranch Dinner Triangle (x=7..15, y=10..20)
    # Left angled bar from (11,10) down-left to (7,18)
    left_pts = [(11, 10), (10, 12), (9, 14), (8, 16), (7, 18)]
    for lx, ly in left_pts:
        c.px(lx, ly, stl[6])
        c.px(lx, ly + 1, stl[4])
        c.px(lx + 1, ly + 1, kur[1])

    # Right angled bar from (11,10) down-right to (15,19)
    right_pts = [(11, 10), (12, 12), (13, 14), (14, 16), (15, 18), (15, 19)]
    for rx, ry in right_pts:
        c.px(rx, ry, stl[4])
        c.px(rx - 1, ry + 1, kur[1])
    c.px(11, 10, stl[6])

    # Bottom horizontal ringing bar (x=9..15, y=19..20) leaving classic open gap at (7..8, 19..20)!
    c.hline(9, 15, 19, stl[5])
    c.hline(9, 15, 20, kur[1])
    c.px(9, 18, stl[6])  # curled open scroll tip

    # Forged Steel Striker Wand hanging on rawhide thong from post peg (x=7..8, y=21..27)
    c.px(6, 17, stl[5])             # iron nail peg
    c.vline(7, 18, 21, cha[4])      # leather cord
    c.vline(7, 22, 27, stl[6])      # gleaming iron striker rod
    c.vline(8, 22, 27, kur[2])
    c.px(7, 22, stl[4])

    return c


# ==============================================================================
# 7. fm-w03-rnc-wind.png — 32x64 (2x4, Class A)
# 목장 소형 금속 바람개비 양수 풍차: Slender steel lattice ranch windmill tower with spinning multi-blade wheel.
# ==============================================================================
def make_rnc_wind() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    sol = R["soil"]
    stn = R["stone"]
    flg = R["flagstone"]
    wd = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    wht = R["white"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    gls = R["glass"]

    # Ground contact shadow
    c.rect(4, 59, 28, 62, sol[1])
    c.rect(5, 59, 27, 61, sol[0])

    # 3/4 Stone & Timber Wellhead Base Platform (x=5..26, y=50..60)
    c.rect(5, 50, 26, 60, stn[0])
    # 5px deep 3/4 wellhead plank-and-curb top surface (y=50..54)
    c.rect(6, 51, 25, 54, stn[5])
    c.hline(6, 25, 51, stn[6])
    c.rect(8, 51, 23, 53, flw[4])
    c.hline(8, 23, 51, ced[5])
    c.hline(8, 23, 52, flw[3])
    # 5px dressed stone masonry front wall (y=55..59)
    c.rect(6, 55, 25, 59, stn[3])
    c.hline(6, 25, 55, stn[4])
    c.hline(6, 25, 57, stn[1])
    for mx in (11, 17, 22):
        c.vline(mx, 55, 57, stn[1])
        c.vline(mx - 2, 57, 59, stn[1])
    c.rect(7, 55, 10, 56, flg[4])
    c.rect(18, 55, 21, 56, stn[2])

    # Central vertical well pump cylinder + brass cap + water spout (x=14..20, y=46..53)
    c.rect(14, 46, 17, 53, kur[1])
    c.vline(15, 47, 52, stl[5])
    c.vline(16, 47, 52, stl[3])
    c.hline(14, 17, 46, yel[4])
    c.hline(17, 20, 49, stl[4])
    c.px(20, 50, stl[3])
    c.px(20, 51, gls[5])  # fresh water drop

    # Slender Tapered 4-Leg Steel Lattice Tower (y=22..52)
    # Rear 2 lattice legs first (darker inner steel for 3/4 depth)
    c.line(13, 23, 10, 51, ibu[2])
    c.line(18, 23, 21, 51, ibu[2])
    for gy in (30, 38, 46):
        span = int((gy - 22) * 0.14)
        c.hline(12 - span, 19 + span, gy, ibu[2])

    # Central reciprocating pump rod running straight down tower center
    c.vline(15, 17, 46, stl[4])
    c.px(15, 27, stl[6])
    c.px(15, 36, stl[6])

    # Front X-bracing diagonal struts across 3 lattice bays
    bays = [(24, 32, 11, 20, 9, 22), (32, 41, 9, 22, 8, 23), (41, 50, 8, 23, 7, 24)]
    for y_top, y_bot, lx_t, rx_t, lx_b, rx_b in bays:
        c.line(lx_t + 1, y_top, rx_b - 1, y_bot, stl[3])
        c.line(rx_t - 1, y_top, lx_b + 1, y_bot, stl[4])
        c.hline(lx_b, rx_b, y_bot, stl[5])
        c.hline(lx_b, rx_b, y_bot + 1, kur[1])

    # Front 2 angle-iron tower legs (sunlit left highlight + crisp dark steel edge)
    for y in range(23, 53):
        t = (y - 23) / 29.0
        lx = int(round(11 - t * 4.2))
        rx = int(round(20 + t * 4.2))
        c.px(lx, y, stl[6])
        c.px(lx + 1, y, kur[1])
        c.px(rx - 1, y, stl[4])
        c.px(rx, y, kur[1])

    # 3/4 Wooden Maintenance Platform near top of tower (x=9..22, y=21..24)
    c.rect(9, 21, 22, 24, wd[1])
    c.hline(10, 21, 21, ced[5])     # 3/4 platform top
    c.hline(10, 21, 22, flw[4])
    c.hline(10, 21, 23, wd[3])      # front edge

    # Turntable mast neck (x=14..17, y=13..20)
    c.rect(14, 13, 17, 20, kur[1])
    c.vline(15, 14, 20, stl[5])
    c.vline(16, 14, 20, stl[3])

    # Galvanized Tail Rudder Vane Extending Back-Right (x=17..30, y=5..15)
    c.line(16, 12, 23, 10, kur[1])
    c.line(16, 11, 23, 9, stl[5])
    for x in range(22, 31):
        y_top = 7 - ((x - 22) // 3)
        y_bot = 13 + ((x - 22) // 4)
        for y in range(y_top, y_bot + 1):
            if x in (22, 30) or y in (y_top, y_bot):
                c.px(x, y, stl[2] if y > y_top else stl[5])
            elif x in (25, 28):
                # Classic barn-red ranch tail stripes
                c.px(x, y, red[4] if y < 11 else mpl[3])
            else:
                c.px(x, y, stl[6] if y < 10 else stl[4])

    # Multi-Blade Galvanized Windmill Rotor Wheel (cx=13, cy=12, r=10.2, x=2..23, y=2..22)
    cx, cy = 13, 12
    r_outer = 10.2
    r_inner = 5.4
    # Outer collector hoop & inner stiffening ring
    for dy in range(-11, 12):
        for dx in range(-11, 12):
            d = math.hypot(dx * 1.06, dy)  # slight 3/4 foreshortening
            if 9.5 <= d <= 10.5:
                c.px(cx + dx, cy + dy, stl[5] if (dx + dy < 0) else stl[2])
            elif 5.1 <= d <= 5.8:
                c.px(cx + dx, cy + dy, stl[4] if (dx + dy < 0) else ibu[2])

    # 12 pitched galvanized fan blades with crisp sky gaps between vanes
    for b_idx in range(12):
        ang = b_idx * (math.pi / 6.0) + 0.18
        ang_side = ang + 0.22  # pitched blade width
        sunlit = (math.cos(ang) + math.sin(ang)) < 0.25
        c_vane = wht[5] if (math.cos(ang) + math.sin(ang)) < -0.6 else (stl[6] if sunlit else stl[4])
        c_edge = stl[3] if sunlit else ibu[2]
        for step in range(6, 20):
            rad = step * 0.5
            bx0 = int(round(cx + (math.cos(ang) * rad) / 1.06))
            by0 = int(round(cy + math.sin(ang) * rad))
            bx1 = int(round(cx + (math.cos(ang_side) * rad) / 1.06))
            by1 = int(round(cy + math.sin(ang_side) * rad))
            c.px(bx0, by0, c_vane)
            if (bx1, by1) != (bx0, by0):
                c.px(bx1, by1, c_edge)

    # Protruding 3/4 Cast-Iron Rotor Hub Nose Cone
    c.rect(cx - 2, cy - 2, cx + 1, cy + 2, kur[1])
    c.rect(cx - 1, cy - 1, cx, cy + 1, stl[4])
    c.px(cx - 1, cy - 1, wht[6])

    return c


# ==============================================================================
# 8. fm-w03-rnc-brand.png — 32x32 (2x2, Class A)
# 목장 대장 화로·말편자 작업대: Portable ranch farrier box with iron horseshoes, rasp, and hoof-trimming tools.
# ==============================================================================
def make_rnc_brand() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    sol = R["soil"]
    wd = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    mpl = R["maple"]
    org = R["orange"]
    yel = R["yellow"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]

    # Ground contact shadow
    c.rect(3, 27, 29, 30, sol[1])
    c.rect(4, 27, 28, 29, sol[0])

    # Sturdy Portable Oak Farrier Workbench & Forge Box (x=3..27, y=9..28)
    # 4 corner legs (y=25..28)
    for lx in (4, 24):
        c.rect(lx, 25, lx + 2, 28, wd[0])
        c.vline(lx + 1, 25, 27, cha[4] if lx == 4 else wd[3])

    # Main workbench box frame (x=3..27, y=9..25)
    c.rect(3, 9, 27, 25, wd[0])
    # 7px Deep 3/4 Top Work Surface (y=9..15)
    c.rect(4, 10, 26, 15, flw[4])
    c.hline(4, 26, 9, wd[1])
    c.hline(4, 26, 10, ced[5])
    # 1px crisp front edge highlight (y=16)
    c.hline(4, 26, 16, cha[6])

    # Left Top Zone (x=5..14, y=8..15): Raised Cast-Iron Charcoal Forge Brazier Pan
    c.rect(5, 8, 14, 15, kur[1])
    c.hline(5, 14, 8, stl[4])       # 3/4 sunlit iron pan rim
    c.vline(5, 8, 14, stl[4])
    c.hline(5, 14, 15, kur[0])
    # Glowing charcoal & hot ranch forge embers inside pan (x=6..13, y=9..14)
    c.rect(6, 9, 13, 14, kur[0])
    c.rect(7, 10, 12, 13, mpl[2])
    c.rect(8, 10, 11, 13, mpl[4])
    c.px(9, 11, aka[6])
    c.px(10, 11, yel[5])
    c.px(9, 12, org[4])
    c.px(11, 12, aka[5])
    c.px(7, 13, mpl[3])
    c.px(12, 10, aka[5])

    # Branding / farrier iron rod heating in coals & sticking out front-left (x=1..9, y=12..14)
    c.px(9, 12, yel[5])
    c.px(8, 12, aka[6])
    c.hline(4, 7, 13, stl[4])
    c.hline(4, 7, 14, kur[1])
    c.rect(1, 13, 3, 14, cha[5])    # wooden handle grip
    c.px(1, 14, wd[1])

    # Center Wooden Carry-Handle Partition (x=15..16, y=5..15)
    c.rect(15, 5, 16, 15, wd[1])
    c.hline(14, 17, 5, ced[5])      # handle top bar
    c.hline(14, 17, 6, cha[4])
    c.vline(15, 7, 15, flw[4])

    # Right Top Zone (x=17..26, y=10..15): Recessed Tool Tray + Mini Horn Anvil + Hoof Rasp
    c.rect(17, 11, 25, 14, flw[2])
    # Mini horned farrier anvil mounted on tray (x=17..22, y=7..12)
    c.hline(18, 22, 7, stl[6])      # 3/4 flat polished anvil face
    c.hline(17, 22, 8, stl[5])      # pointed horn at x=17
    c.px(16, 8, stl[4])
    c.rect(19, 9, 21, 11, kur[2])   # anvil waist
    c.hline(18, 22, 12, kur[1])     # anvil foot
    # Steel hoof rasp lying diagonally on right tray (x=22..26, y=10..15)
    c.line(22, 14, 25, 11, stl[5])
    c.line(23, 14, 25, 12, ibu[3])
    c.px(25, 10, aka[5])            # red wooden rasp handle
    c.px(26, 10, aka[3])

    # Front Elevation of Farrier Box (y=17..24): Dovetailed Oak + Iron Horseshoe Rack
    c.rect(4, 17, 26, 24, cha[4])
    c.hline(4, 26, 17, wd[2])       # lip shadow under top overhang
    c.hline(4, 26, 21, wd[2])       # plank seam
    c.hline(4, 26, 24, wd[2])
    # Iron corner brackets
    for bx in (4, 26):
        c.vline(bx, 17, 24, kur[2])
        c.px(bx, 18, stl[5])
        c.px(bx, 23, stl[4])

    # Front wrought-iron tool rail (x=6..24, y=18)
    c.hline(6, 24, 18, kur[1])
    c.hline(6, 24, 17, stl[3])

    # Two crisp U-shaped iron horseshoes hanging on the front rack (x=7..11 and x=13..17, y=19..23)
    for hx in (7, 13):
        c.vline(hx, 19, 22, stl[5])
        c.vline(hx + 3, 19, 22, stl[4])
        c.hline(hx + 1, hx + 2, 23, stl[6])
        c.px(hx + 1, 22, kur[1])
        c.px(hx + 2, 22, kur[1])

    # Hanging hoof nippers / pincers on right of rack (x=20..23, y=18..24)
    c.px(21, 18, kur[1])
    c.px(22, 18, stl[5])
    c.px(20, 19, stl[5])
    c.px(23, 19, stl[4])
    c.px(21, 20, stl[5])
    c.px(22, 20, kur[2])
    c.vline(20, 21, 24, kur[1])
    c.vline(23, 21, 24, stl[3])

    return c


# ==============================================================================
# 9. fm-w03-rnc-trough.png — 48x32 (3x2, Class A)
# 대목장 아연도금 타원형 급수 통: Corrugated galvanized steel livestock water tank brimming with clear spring water.
# ==============================================================================
def make_rnc_trough() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    wht = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground contact shadow (stadium silhouette shifted +1,+2)
    for y in range(22, 30):
        for x in range(4, 46):
            cx_ref = 14 if x < 14 else (35 if x > 35 else x)
            if ((x - cx_ref) / 10.5) ** 2 + ((y - 24.5) / 5.0) ** 2 <= 1.0:
                c.px(x, y, sol[0] if y <= 28 else sol[1])

    # Stadium tank horizontal geometry: x in [3..44], left cap center x=13, right cap center x=34, rx=10
    # 3/4 Top Opening Stadium centered at cy_top = 9.5, ry_top = 5.5 (12px deep visible top plane!)
    # Vertical Corrugated Front Wall depth = 11px below front rim curve!
    front_rim_y: dict[int, int] = {}
    back_rim_y: dict[int, int] = {}
    for x in range(3, 45):
        cx_cap = 13 if x < 13 else (34 if x > 34 else x)
        dx_norm = min(1.0, abs(x - cx_cap) / 10.2)
        half_ry = 5.5 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_back = int(round(9.5 - half_ry))
        y_front = int(round(9.5 + half_ry))
        back_rim_y[x] = y_back
        front_rim_y[x] = y_front

    # 1) Corrugated Galvanized Steel Vertical Front Wall (from front_rim_y[x] down +11px)
    wall_h = 11
    for x in range(3, 45):
        yf = front_rim_y[x]
        yb = yf + wall_h
        # Horizontal cylindrical zinc reflectance (top-left sunlight)
        if x in (3, 44):
            base_idx = 1
        elif x <= 7:
            base_idx = 4
        elif x <= 17:
            base_idx = 6  # bright silvery galvanized specular zone
        elif x <= 29:
            base_idx = 4  # clean mid zinc
        elif x <= 38:
            base_idx = 3
        else:
            base_idx = 2  # cool shaded right curvature

        for dy in range(1, wall_h + 1):
            y = yf + dy
            if x in (3, 44) or dy == wall_h:
                c.px(x, y, stl[1] if dy < wall_h else kur[1])
                continue
            if dy == 1:
                # Crisp shadow directly beneath rolled top pipe rim
                c.px(x, y, stl[1] if x > 28 else stl[2])
                continue

            # 3 horizontal corrugation ribs at dy in (2..3, 5..6, 8..9)
            if dy in (2, 5, 8):
                idx = min(7, base_idx + 1)
                col = ibu[idx]
            elif dy in (4, 7):
                idx = max(1, base_idx - 1)
                col = stl[min(6, idx)]
            else:
                col = ibu[base_idx]

            c.px(x, y, col)

    # Vertical riveted tank seam at x=24 & brass drain plug at bottom-right (x=33..34)
    yf_mid = front_rim_y[24]
    for dy in range(2, wall_h):
        c.px(24, yf_mid + dy, stl[2])
        if dy in (3, 6, 9):
            c.px(25, yf_mid + dy, stl[6])
    c.rect(33, front_rim_y[33] + 8, 34, front_rim_y[33] + 9, cha[5])
    c.px(33, front_rim_y[33] + 8, yel[4])
    c.px(34, front_rim_y[33] + 9, kur[2])

    # 2) 3/4 Top Oval Rim + Wet Inner North Wall + Brimming Crystal Spring Water
    for x in range(3, 45):
        yb = back_rim_y[x]
        yf = front_rim_y[x]
        for y in range(yb, yf + 1):
            # Rolled galvanized tubular steel rim (outer 1-2px ring)
            if y == yb:
                c.px(x, y, stl[2] if x > 30 else stl[3])
            elif y == yb + 1:
                c.px(x, y, wht[5] if x < 24 else stl[5])
            elif y == yf:
                c.px(x, y, stl[6] if x < 28 else stl[4])
            elif x in (3, 4, 43, 44):
                c.px(x, y, stl[6] if x <= 4 else stl[3])
            elif y == yb + 2:
                # Shaded wet inner zinc wall just above waterline
                c.px(x, y, ibu[2] if x < 24 else stl[1])
            else:
                # Brimming clear spring water basin!
                w_depth = y - (yb + 3)
                if w_depth <= 0:
                    col = gls[2]  # cool north rim cast shadow in water
                elif w_depth <= 2:
                    col = gls[3] if ((x + y) % 4 != 0) else tel[2]
                elif w_depth <= 4:
                    col = gls[4] if ((x + y) % 3 != 0) else tel[3]
                else:
                    col = gls[5]
                c.px(x, y, col)

    # Crisp horizontal spring-water surface ripples & specular meniscus sparkles
    c.hline(10, 17, 10, gls[6])
    c.hline(12, 15, 10, wht[6])
    c.hline(23, 31, 12, gls[6])
    c.hline(25, 27, 12, wht[6])
    c.hline(17, 22, 13, tel[4])
    c.hline(32, 37, 10, gls[5])

    # Brass float-valve & inlet clamp mounted on back-left rim (x=11..15, y=3..8)
    c.rect(11, 3, 14, 6, kur[1])
    c.hline(11, 14, 3, stl[5])
    c.rect(12, 4, 13, 5, stl[4])
    c.rect(12, 6, 15, 8, cha[5])    # copper/brass float housing inside tank rim
    c.px(13, 6, yel[5])
    c.px(12, 9, wht[6])             # water inlet ripple glint

    return c


# ==============================================================================
# 10. fm-w03-rnc-hoof.png — 32x32 (2x2, Class C, decal=true)
# 목초지 흙길 말발굽 자국(바닥): Walkable dirt corral decal stamped with crisp horseshoe prints.
# ==============================================================================
def _stamp_hoofprint(c: Canvas, cx: int, cy: int) -> None:
    """Stamp a crisp 6x6 U-shaped horseshoe print facing upper-right into soft corral dirt."""
    sol = R["soil"]
    ear = R["earth"]

    # Indented U-arch horseshoe groove (toe toward upper-right, open heels toward lower-left)
    shoe_pts = [
        (cx - 2, cy), (cx - 1, cy - 1), (cx, cy - 2), (cx + 1, cy - 2),
        (cx + 2, cy - 1), (cx + 2, cy), (cx + 1, cy + 1), (cx, cy + 2),
    ]
    for sx, sy in shoe_pts:
        c.px(sx, sy, sol[1])
    # Heel calk impressions
    c.px(cx - 2, cy + 1, sol[2])
    c.px(cx - 1, cy + 2, sol[2])
    # Subtle sunlit displaced loam rim on lower-right edge of shoe print
    for rx, ry in [(cx + 3, cy), (cx + 2, cy + 1), (cx + 1, cy + 2)]:
        if c.get_a(rx, ry) == 255:
            c.px(rx, ry, ear[4])
    # Central frog mound inside horseshoe arch
    c.px(cx, cy, ear[2])
    c.px(cx + 1, cy - 1, sol[3])


def make_rnc_hoof() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ear = R["earth"]
    sol = R["soil"]
    strw = R["straw"]
    stn = R["stone"]

    # Flat walkable organic corral dirt trail patch (calm low-contrast earth/soil, zero drop shadow)
    for y in range(2, 30):
        for x in range(2, 30):
            # Organic diagonal trail envelope + scalloped natural loam edges
            nx = (x - 15.5) / 13.8
            ny = (y - 15.5) / 13.8
            diag_pull = -0.18 * nx * ny
            wobble = 0.06 * math.sin(x * 0.9 + y * 0.5) + 0.05 * math.cos(y * 1.1 - x * 0.4)
            dist = nx * nx + ny * ny + diag_pull + wobble
            if dist <= 0.96:
                if dist >= 0.80:
                    # Feathered outer dirt border
                    if (x * 3 + y * 5) % 4 == 0 and dist >= 0.89:
                        continue
                    col = ear[1] if ((x + y) % 2 == 0) else sol[2]
                elif dist >= 0.55:
                    col = ear[2] if ((x * 3 + y) % 3 != 0) else ear[3]
                else:
                    # Soft compacted inner corral loam
                    col = ear[3] if ((x + y * 2) % 4 != 0) else ear[2]
                c.px(x, y, col)

    # Subtle flat straw wisps & tiny corral pebbles (walkable low contrast)
    for sx, sy, col in [
        (7, 8, strw[3]), (8, 8, strw[4]),
        (24, 23, strw[3]), (25, 22, strw[4]),
        (15, 26, stn[3]), (16, 6, ear[4]),
        (6, 17, ear[4]), (25, 15, stn[3]),
    ]:
        if c.get_a(sx, sy) == 255:
            c.px(sx, sy, col)

    # 4 Crisp Stamped U-Shaped Horseshoe Hoofprints stepping diagonally across the corral path
    _stamp_hoofprint(c, 9, 23)
    _stamp_hoofprint(c, 20, 20)
    _stamp_hoofprint(c, 11, 13)
    _stamp_hoofprint(c, 21, 9)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w03-rnc-wagon", 4, 3, "Class A", make_rnc_wagon),
    ("fm-w03-rnc-gate", 4, 3, "Class A", make_rnc_gate),
    ("fm-w03-rnc-jump", 4, 2, "Class A", make_rnc_jump),
    ("fm-w03-rnc-post", 3, 2, "Class A", make_rnc_post),
    ("fm-w03-rnc-shed", 4, 3, "Class A", make_rnc_shed),
    ("fm-w03-rnc-bell", 1, 2, "Class A", make_rnc_bell),
    ("fm-w03-rnc-wind", 2, 4, "Class A", make_rnc_wind),
    ("fm-w03-rnc-brand", 2, 2, "Class A", make_rnc_brand),
    ("fm-w03-rnc-trough", 3, 2, "Class A", make_rnc_trough),
    ("fm-w03-rnc-hoof", 2, 2, "Class C (decal)", make_rnc_hoof),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM03 Farm Valley Ranch, Forest, Mine & Harbor - Batch fm03_b04 Ranch Riding Arena, Wagon & Hay (4x + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 10 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 24),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
