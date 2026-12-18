#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM01 batch fm01_b06.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b06
Title: 목장 축사·외양간·가축 먹이·울타리 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45% height + front elevation,
             top-left daylight, soft bottom-right contact shadow; formClass=C decal lies flat on ground).
"""
from __future__ import annotations

import json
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Crisp integer Bresenham line with zero anti-aliasing."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. fm-w01-lv-cow-st (3x2 = 48x32, Class A)
# 외양간 젖소 목재 먹이통·건초 선반
# Timber barn stall manger packed with golden hay and metal salt-lick block.
# ---------------------------------------------------------------------------
def make_lv_cow_st() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    stw = R["straw"]
    stl = R["steel"]
    ibu = R["ibushi"]
    pnk = R["pink"]
    whi = R["white"]
    sol = R["soil"]

    # Soft bottom-right ground contact shadow
    c.rect(5, 28, 38, 29, sol[0])
    c.hline(7, 37, 30, sol[1])
    c.rect(38, 22, 45, 24, sol[0])

    # --- Upper Slatted Hay Rack & Overflowing 3/4 Golden Hay Mound (x=5..34, y=2..17) ---
    # Rear top timber beam (y=3..4)
    c.rect(5, 3, 34, 5, dkw[1])
    c.hline(6, 33, 4, wod[4])

    # Billowing 3/4 Golden Hay Mound packed inside & cresting over the top (x=6..33, y=2..16)
    c.rect(6, 4, 33, 16, cha[3])
    c.rect(6, 4, 33, 12, cha[5])
    # Organic tufted hay crown along top silhouette (y=2..4)
    for tx0, tx1, ty, col in [
        (7, 11, 3, cha[4]), (8, 10, 2, cha[6]), (9, 10, 2, yel[5]),
        (13, 19, 3, cha[5]), (14, 18, 2, yel[4]), (15, 16, 2, yel[5]),
        (21, 26, 3, cha[5]), (22, 25, 2, cha[7]), (23, 24, 2, yel[5]),
        (28, 32, 3, cha[4]), (29, 31, 2, cha[6]),
    ]:
        c.hline(tx0, tx1, ty, col)

    # Layered sunlit hay clusters across 3/4 top hay plane (y=4..10)
    hay_clusters = [
        (7, 4, 5, 2, yel[4]), (8, 4, 3, 1, yel[5]),
        (13, 5, 6, 2, cha[6]), (14, 5, 3, 1, cha[7]),
        (20, 4, 6, 3, yel[4]), (21, 4, 3, 1, yel[5]),
        (27, 5, 5, 2, cha[6]), (28, 5, 2, 1, yel[4]),
        (8, 7, 6, 2, cha[6]), (9, 7, 3, 1, yel[5]),
        (16, 7, 5, 2, org[4]), (17, 7, 2, 1, cha[7]),
        (23, 7, 6, 2, cha[6]), (25, 8, 3, 1, yel[4]),
        (11, 6, 2, 1, cha[3]), (19, 6, 2, 1, yel[2]), (26, 6, 2, 1, cha[3]),
    ]
    for hx, hy, hw, hh, hcol in hay_clusters:
        c.rect(hx, hy, hx + hw - 1, hy + hh - 1, hcol)

    # Front upper timber retaining rail of hay crib (x=5..34, y=9..11)
    c.hline(5, 34, 9, ced[5])
    c.hline(5, 34, 10, ced[3])
    c.hline(5, 34, 11, dkw[1])
    # Golden hay wisps spilling over the front retaining rail!
    for sx, sy, scol in [
        (10, 9, yel[5]), (11, 9, cha[7]), (11, 10, yel[4]), (12, 10, cha[6]), (12, 11, cha[5]),
        (22, 9, yel[5]), (23, 9, yel[4]), (23, 10, cha[6]), (24, 10, yel[4]), (21, 10, cha[5]),
    ]:
        c.px(sx, sy, scol)

    # Bulging golden hay behind feeder bars (y=12..16)
    for bx in (6, 10, 15, 20, 25, 30):
        c.rect(bx, 12, bx + 2, 16, cha[5])
        c.px(bx, 12, yel[4])
        c.px(bx + 1, 13, cha[6])
        c.px(bx + 1, 15, cha[3])
        c.px(bx + 2, 16, yel[2])

    # Vertical wooden manger feeder slats (y=11..17)
    for sx in (8, 13, 18, 23, 28, 32):
        c.vline(sx, 11, 17, ced[4])
        c.vline(sx + 1, 11, 17, wod[2])
        c.px(sx, 11, ced[5])

    # --- Lower Heavy Plank Feeding Trough (x=4..35, y=17..28) ---
    c.rect(4, 17, 35, 28, dkw[1])
    # 3/4 Trough interior feed & loose hay (x=6..33, y=17..19)
    c.rect(6, 17, 33, 19, cha[4])
    for gx, gy, gcol in [
        (7, 18, yel[4]), (8, 17, yel[5]), (11, 18, stw[4]), (14, 17, cha[6]),
        (16, 18, yel[4]), (19, 18, org[4]), (22, 17, yel[5]), (25, 18, cha[6]),
        (28, 18, stw[4]), (31, 17, yel[4]),
    ]:
        c.px(gx, gy, gcol)

    # Thick 3/4 Front Plank Rim of Lower Trough (y=19..20)
    c.hline(5, 34, 19, ced[5])
    c.hline(5, 34, 20, ced[6])
    # Loose hay strands hanging over lower trough lip
    c.px(15, 20, yel[5])
    c.px(16, 21, cha[6])
    c.px(27, 20, cha[6])

    # Front Horizontal Oak Planks of Lower Trough (y=21..27)
    c.rect(5, 21, 34, 23, flw[3])
    c.hline(5, 34, 21, flw[4])
    c.hline(5, 34, 24, dkw[1])  # horizontal plank seam
    c.rect(5, 25, 34, 27, wod[3])
    c.hline(5, 34, 27, wod[2])
    # Wood grain knots & highlights
    for wx, wy, wcol in [(10, 22, flw[4]), (11, 22, ced[5]), (21, 22, wod[3]), (14, 26, flw[3]), (26, 25, flw[3])]:
        c.px(wx, wy, wcol)

    # --- Left & Right Main Barn Stall Posts (x=2..5 and x=34..37, y=3..29) ---
    for px0 in (2, 34):
        c.rect(px0, 3, px0 + 3, 29, dkw[1])
        # 3/4 Square Post Cap (y=4..6)
        c.rect(px0 + 1, 4, px0 + 2, 5, ced[5])
        c.hline(px0 + 1, px0 + 2, 6, ced[6])
        c.hline(px0 + 1, px0 + 2, 7, wod[2])
        # Post vertical shaft (y=8..28)
        c.vline(px0 + 1, 8, 28, ced[4])
        c.vline(px0 + 2, 8, 28, wod[3])
        # Forged iron corner straps at trough level (y=19..27)
        c.rect(px0, 19, px0 + 3, 20, stl[2])
        c.px(px0 + 1, 19, ibu[6])
        c.rect(px0, 26, px0 + 3, 27, stl[2])
        c.px(px0 + 1, 26, ibu[5])

    # Center block foot under trough (x=18..21, y=27..29)
    c.rect(18, 27, 21, 29, dkw[1])
    c.hline(19, 20, 28, wod[3])

    # --- Right-Side Mounted Metal Holder & Himalayan Salt-Lick Block (x=37..45, y=10..22) ---
    # Galvanized steel mounting bracket & lower catch tray
    c.rect(37, 15, 45, 22, stl[1])
    c.rect(38, 19, 44, 21, stl[3])
    c.hline(38, 44, 19, ibu[6])  # bright front steel tray lip
    c.hline(37, 38, 17, stl[4])  # post mounting bolt flange
    c.px(37, 17, ibu[6])

    # 3/4 Cubic Pink-White Mineral Salt-Lick Block (x=38..44, y=10..19)
    c.rect(38, 10, 44, 19, pnk[1])
    # 3/4 Top plane of salt block (y=11..14 -> 4px deep top!)
    c.rect(39, 11, 43, 14, pnk[4])
    c.hline(39, 41, 11, pnk[5])
    c.px(39, 12, whi[6])         # crisp top-left crystalline glint
    c.hline(39, 43, 14, pnk[5])  # front top edge
    c.rect(40, 12, 42, 13, pnk[3])  # smooth cow-licked shallow dimple on top
    # Front vertical face of salt block (y=15..18)
    c.rect(39, 15, 43, 18, pnk[3])
    c.vline(39, 15, 18, pnk[4])
    c.vline(43, 15, 18, pnk[2])
    c.px(41, 16, whi[5])

    # Stray fallen golden straw wisps on barn floor in front
    c.line(9, 29, 12, 30, yel[4])
    c.px(10, 29, yel[5])
    c.line(25, 30, 28, 29, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-lv-milk-cn (2x2 = 32x32, Class A)
# 은빛 스테인리스 우유 통 3개 묶음
# Cluster of classic polished steel dairy milk churn cans with side handles.
# ---------------------------------------------------------------------------
def draw_milk_churn(
    c: Canvas,
    cx: int,
    top_y: int,
    bot_y: int,
    stripe_ramp: list[RGBA] | None = None,
    has_tag: bool = False,
) -> None:
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    cre = R["cream"]
    red = R["red"]

    # 1) Top central lid loop handle (top_y .. top_y+1)
    c.rect(cx - 2, top_y, cx + 2, top_y + 1, stl[1])
    c.hline(cx - 1, cx + 1, top_y, ibu[6])
    c.px(cx - 1, top_y, whi[6])

    # 2) 3/4 Elliptical Mushroom Lid Top Plane (top_y+1 .. top_y+5 -> 5px tall 3/4 lid)
    ly0 = top_y + 1
    c.hline(cx - 3, cx + 3, ly0, stl[1])
    c.rect(cx - 4, ly0 + 1, cx + 4, ly0 + 3, stl[1])
    c.hline(cx - 3, cx + 3, ly0 + 4, stl[1])
    # Brushed steel top plane interior
    c.hline(cx - 2, cx + 2, ly0 + 1, ibu[6])
    c.rect(cx - 3, ly0 + 2, cx + 3, ly0 + 3, ibu[5])
    c.px(cx - 2, ly0 + 1, whi[6])
    c.px(cx - 3, ly0 + 2, whi[6])
    c.px(cx - 2, ly0 + 2, ibu[7])
    c.px(cx + 2, ly0 + 2, ibu[4])
    c.px(cx + 3, ly0 + 3, stl[3])
    # Front rim highlight of mushroom cap
    c.hline(cx - 2, cx + 2, ly0 + 4, ibu[6])
    c.px(cx - 1, ly0 + 4, whi[6])

    # 3) Narrowed concave neck collar (ly0+5 .. ly0+6)
    ny0 = ly0 + 5
    c.rect(cx - 3, ny0, cx + 3, ny0 + 1, stl[1])
    c.hline(cx - 2, cx + 2, ny0, stl[2])      # under-lid ring shadow
    c.hline(cx - 2, cx + 2, ny0 + 1, ibu[4])
    c.px(cx - 1, ny0 + 1, whi[6])             # neck specular reflection
    c.px(cx + 2, ny0 + 1, stl[2])

    # 4) Twin curved steel side handles on shoulders (ny0+2 .. ny0+5)
    hy0 = ny0 + 2
    # Left C-handle
    c.rect(cx - 6, hy0, cx - 5, hy0 + 3, stl[1])
    c.vline(cx - 6, hy0 + 1, hy0 + 2, ibu[6])
    c.px(cx - 5, hy0 + 1, None)  # crisp open handle loop
    # Right C-handle
    c.rect(cx + 5, hy0, cx + 6, hy0 + 3, stl[1])
    c.vline(cx + 6, hy0 + 1, hy0 + 2, ibu[4])
    c.px(cx + 5, hy0 + 1, None)

    # 5) Conical flared shoulder sloping out to drum width (hy0 .. hy0+2)
    c.rect(cx - 4, hy0, cx + 4, hy0, stl[1])
    c.hline(cx - 3, cx + 3, hy0, ibu[6])
    c.px(cx - 2, hy0, whi[6])
    c.px(cx + 3, hy0, stl[3])

    c.rect(cx - 5, hy0 + 1, cx + 5, hy0 + 2, stl[1])
    for sy in (hy0 + 1, hy0 + 2):
        c.px(cx - 4, sy, ibu[5])
        c.px(cx - 3, sy, ibu[7])
        c.px(cx - 2, sy, whi[6])
        c.px(cx - 1, sy, ibu[6])
        c.px(cx, sy, ibu[5])
        c.px(cx + 1, sy, ibu[4])
        c.px(cx + 2, sy, stl[3])
        c.px(cx + 3, sy, stl[2])
        c.px(cx + 4, sy, ibu[3])

    # Welded shoulder hoop ring at hy0+3
    by0 = hy0 + 3
    c.hline(cx - 5, cx + 5, by0, stl[1])
    c.hline(cx - 4, cx + 4, by0, ibu[6])
    c.px(cx - 2, by0, whi[6])
    c.px(cx + 3, by0, stl[3])

    # 6) Cylindrical Main Drum Body (by0+1 .. bot_y-2)
    # Anisotropic vertical stainless reflection ramp across dx = -4..+4
    body_cols = [
        ibu[4],  # -4 soft left edge
        ibu[6],  # -3 bright metallic ramp
        whi[6],  # -2 crisp specular core
        ibu[6],  # -1 bright metallic ramp
        ibu[5],  #  0 brushed steel center
        ibu[4],  # +1 cool steel mid
        stl[3],  # +2 cylinder shadow
        stl[2],  # +3 core terminator
        ibu[3],  # +4 right rim bounce light
    ]
    for y in range(by0 + 1, bot_y - 1):
        c.px(cx - 5, y, stl[1])
        c.px(cx + 5, y, stl[0])
        for idx_c, dx in enumerate(range(-4, 5)):
            col = body_cols[idx_c]
            # Subtle brushed metal break midway
            if dx == -2 and (y - by0) % 5 == 3:
                col = ibu[7]
            c.px(cx + dx, y, col)

    # Optional painted farm ID band across upper cylinder
    if stripe_ramp is not None and by0 + 2 < bot_y - 2:
        sy = by0 + 2
        c.px(cx - 4, sy, stripe_ramp[3])
        c.px(cx - 3, sy, stripe_ramp[4])
        c.px(cx - 2, sy, stripe_ramp[5])
        c.px(cx - 1, sy, stripe_ramp[4])
        c.px(cx, sy, stripe_ramp[3])
        c.px(cx + 1, sy, stripe_ramp[3])
        c.px(cx + 2, sy, stripe_ramp[2])
        c.px(cx + 3, sy, stripe_ramp[1])
        c.px(cx + 4, sy, stripe_ramp[2])

    # 7) Reinforced Bottom Foot Ring (bot_y-1 .. bot_y)
    c.hline(cx - 5, cx + 5, bot_y - 1, stl[1])
    c.hline(cx - 4, cx + 4, bot_y - 1, ibu[5])
    c.px(cx - 2, bot_y - 1, whi[6])
    c.px(cx + 3, bot_y - 1, stl[2])
    c.hline(cx - 4, cx + 4, bot_y, stl[1])
    c.hline(cx - 3, cx + 3, bot_y, stl[2])
    c.hline(cx - 2, cx, bot_y, ibu[4])

    # Optional hanging cream paper dairy quality tag on right shoulder handle
    if has_tag:
        c.px(cx + 5, hy0 + 3, red[3])
        c.rect(cx + 4, hy0 + 4, cx + 6, hy0 + 7, cre[1])
        c.rect(cx + 4, hy0 + 4, cx + 5, hy0 + 6, whi[6])
        c.px(cx + 5, hy0 + 5, red[4])


def make_lv_milk_cn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    pav = R["pavement"]
    blu = R["blue"]
    red = R["red"]

    # Ground contact shadow under triangular cluster of 3 churns
    c.ellipse(16.5, 26.0, 12.5, 3.8, pav[0])
    c.ellipse(16.0, 28.5, 8.0, 2.2, pav[0])

    # 1) Rear-Left Tall Churn (blue dairy stripe)
    draw_milk_churn(c, cx=9, top_y=2, bot_y=25, stripe_ramp=blu, has_tag=False)
    # 2) Rear-Right Medium Churn (red dairy stripe)
    draw_milk_churn(c, cx=22, top_y=4, bot_y=26, stripe_ramp=red, has_tag=False)
    # 3) Front-Center Hero Churn overlapping both rear churns + cream dairy tag
    draw_milk_churn(c, cx=15, top_y=7, bot_y=29, stripe_ramp=None, has_tag=True)

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-lv-pig-tr (3x2 = 48x32, Class A)
# 돼지 우리 원목 여물통·진흙 구유
# Sturdy plank pig trough filled with mash beside a wooden bucket.
# ---------------------------------------------------------------------------
def make_lv_pig_tr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    sol = R["soil"]
    ear = R["earth"]
    yel = R["yellow"]
    org = R["orange"]
    stw = R["straw"]
    cha = R["cha"]
    grn = R["green"]
    cre = R["cream"]
    stl = R["steel"]
    ibu = R["ibushi"]

    # Damp muddy pigpen ground puddle under trough & bucket (organic flat base patch)
    c.ellipse(18.0, 27.5, 16.0, 3.0, sol[0])
    c.ellipse(17.5, 27.0, 13.5, 2.2, sol[1])
    c.ellipse(40.5, 28.0, 5.8, 2.0, sol[0])
    for mx, my, mcol in [
        (3, 29, sol[1]), (8, 30, ear[0]), (15, 29, sol[2]), (24, 30, sol[1]),
        (31, 29, ear[1]), (12, 28, sol[2]),
    ]:
        c.px(mx, my, mcol)

    # --- Left-to-Center: Heavy Plank Pig Trough (x=1..34, y=9..28) ---
    # Trough central body (x=5..30, y=10..26)
    c.rect(5, 10, 30, 26, dkw[1])

    # 1) 3/4 Open Top Plane of Trough (y=10..19 -> 10px deep visible top!)
    # Rear plank top thickness (y=10..11)
    c.hline(6, 29, 10, wod[3])
    c.hline(6, 29, 11, ced[4])
    c.hline(6, 29, 12, dkw[1])  # inner rear wall shadow

    # Brimming chunky golden grain & veggie mash (x=6..29, y=13..17)
    c.rect(6, 13, 29, 17, yel[3])
    # Sculpt lumpy porridge & chopped root-vegetable chunks
    mash_details = [
        (7, 13, 4, 2, yel[4]), (8, 14, 2, 1, yel[5]),
        (12, 14, 5, 2, stw[4]), (13, 14, 2, 1, cre[5]),
        (18, 13, 5, 3, yel[4]), (19, 14, 3, 1, yel[5]),
        (24, 14, 4, 2, cha[6]), (25, 14, 2, 1, yel[5]),
        (9, 16, 5, 2, cha[5]), (16, 16, 4, 2, stw[3]), (22, 16, 5, 2, yel[3]),
    ]
    for mx0, my0, mw, mh, mcol in mash_details:
        c.rect(mx0, my0, mx0 + mw - 1, my0 + mh - 1, mcol)
    # Diced carrot/pumpkin bits & green cabbage scraps in pig mash
    for vx, vy, vcol in [
        (9, 15, org[4]), (10, 15, org[5]), (15, 14, grn[4]), (16, 15, grn[3]),
        (21, 15, org[4]), (22, 16, org[3]), (26, 15, grn[4]), (12, 16, cre[5]),
    ]:
        c.px(vx, vy, vcol)

    # Thick 3/4 Front Plank Rim Lip (y=18..19)
    c.hline(5, 30, 18, ced[5])
    c.hline(5, 30, 19, ced[6])

    # 2) Front Plank Elevation of Trough (y=20..26)
    c.rect(6, 20, 29, 22, flw[3])
    c.hline(6, 29, 20, flw[4])
    c.hline(6, 29, 23, dkw[1])  # plank seam
    c.rect(6, 24, 29, 25, wod[3])
    c.hline(6, 29, 26, dkw[1])
    # Small mash spill dripping over front lip at x=14..15
    c.px(14, 18, yel[5])
    c.px(14, 19, yel[4])
    c.px(15, 19, stw[4])
    c.px(14, 20, yel[3])
    # Mud splashes along lower front plank
    for sx, sy in [(8, 25), (9, 24), (19, 25), (20, 25), (26, 24), (27, 25)]:
        c.px(sx, sy, sol[1])

    # Center forged-iron strap clamp (x=17..18, y=18..26)
    c.rect(17, 18, 18, 26, stl[1])
    c.vline(17, 18, 25, stl[4])
    c.px(17, 18, ibu[6])
    c.px(17, 22, ibu[5])

    # Splayed Anti-Tip Notched End Trestle Cheeks (Left x=1..5, Right x=30..34, y=9..28)
    for is_left in (True, False):
        tx0 = 2 if is_left else 30
        tx1 = 5 if is_left else 33
        # Upper vertical cheek block (y=9..22)
        c.rect(tx0, 9, tx1, 23, dkw[1])
        # 3/4 Top surface of end board (y=10..12)
        c.rect(tx0 + 1, 10, tx1 - 1, 11, ced[5])
        c.hline(tx0 + 1, tx1 - 1, 12, ced[6])
        # Front cheek face
        c.rect(tx0 + 1, 13, tx1 - 1, 23, ced[3] if is_left else wod[3])
        c.vline(tx0 + 1, 13, 23, ced[4] if is_left else wod[4])
        # Splayed wide bottom foot (y=23..28)
        fx0 = tx0 - 1
        fx1 = tx1 + 1
        c.rect(fx0, 23, fx1, 28, dkw[1])
        c.rect(fx0 + 1, 24, fx1 - 1, 27, wod[3] if is_left else wod[2])
        c.hline(fx0 + 1, fx1 - 1, 24, ced[4])
        # Muddy foot bottom + iron tie-rod bolt
        c.hline(fx0 + 1, fx1 - 1, 27, sol[1])
        c.px(tx0 + 1, 17, ibu[5])

    # --- Right: Iron-Hooped Wooden Mash Bucket + Stirring Paddle (x=35..46, y=6..28) ---
    # Diagonal wooden stirring paddle handle sticking up-right out of mash (x=41..46, y=6..14)
    c.line(41, 14, 45, 6, dkw[1])
    c.line(42, 14, 46, 6, ced[5])
    c.px(45, 7, ced[6])
    c.px(46, 6, dkw[1])

    # Bucket outer wooden cylinder (x=35..45, y=12..28)
    c.rect(36, 12, 44, 13, dkw[1])
    c.rect(35, 13, 45, 27, dkw[1])
    c.rect(36, 27, 44, 28, dkw[1])

    # 3/4 Elliptical Bucket Rim & Brimming Mash Top (y=13..17 -> 5px 3/4 top!)
    c.hline(36, 44, 13, ced[5])
    c.rect(36, 14, 44, 16, yel[4])
    c.hline(37, 41, 14, yel[5])
    c.px(39, 15, org[4])
    c.px(41, 15, stw[4])
    c.hline(36, 44, 17, ced[6])  # curved front wooden rim lip

    # Vertical oak staves on bucket body (y=18..27)
    stave_cols = [ced[4], ced[5], flw[4], flw[3], wod[4], dkw[2], wod[3], wod[2], wod[1]]
    for idx_s, sx in enumerate(range(36, 45)):
        c.vline(sx, 18, 27, stave_cols[idx_s])

    # Two forged steel barrel hoops (y=19 and y=25)
    for hy in (19, 25):
        c.hline(35, 45, hy, stl[1])
        c.hline(36, 44, hy, stl[3])
        c.hline(37, 39, hy, ibu[5])
        c.px(37, hy, ibu[6])

    # Curved steel wire bail handle resting across front of bucket (y=20..22)
    c.px(35, 17, ibu[5])
    c.px(45, 17, stl[3])
    c.px(36, 20, ibu[5])
    c.hline(37, 43, 21, ibu[6])
    c.px(44, 20, stl[4])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-lv-sheep-p (3x2 = 48x32, Class A)
# 양털 깎기 작업대·양털 자루 바구니
# Farmyard shearing bench paired with wicker baskets overflowing with fluffy white wool.
# ---------------------------------------------------------------------------
def draw_wool_cloud(c: Canvas, puffs: list[tuple[float, float, float, float]]) -> None:
    """Render soft multi-pixel fluffy white sheep-fleece cloud with coolwhite contour."""
    whi = R["white"]
    cwh = R["coolwhite"]
    cre = R["cream"]

    # Pass 1: Soft slate-wool outer contour (never harsh dark ink!)
    for cx, cy, rx, ry in puffs:
        c.ellipse(cx, cy, rx + 0.9, ry + 0.9, cwh[1])
    # Pass 2: Shaded lower wool base
    for cx, cy, rx, ry in puffs:
        c.ellipse(cx, cy, rx, ry, cwh[3])
    # Pass 3: Plump creamy-white mid curls shifted toward top-left sun
    for cx, cy, rx, ry in puffs:
        c.ellipse(cx - 0.3, cy - 0.4, max(1.0, rx - 0.6), max(1.0, ry - 0.5), whi[5])
    # Pass 4: Bright snow-white sunlit crown highlights & subtle curl dimples
    for cx, cy, rx, ry in puffs:
        c.ellipse(cx - 0.8, cy - 0.8, max(0.8, rx * 0.55), max(0.8, ry * 0.5), whi[6])
        c.px(int(cx + rx * 0.4), int(cy + ry * 0.45), cre[3])


def draw_wicker_body(c: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """Render tapered woven willow wicker basket body with braided top rim."""
    cha = R["cha"]
    aka = R["aka"]
    stw = R["straw"]

    # Braided top wicker rim (y0..y0+1)
    c.rect(x0 - 1, y0, x1 + 1, y0 + 1, cha[1])
    for rx in range(x0, x1 + 1):
        col = cha[6] if rx % 2 == 0 else cha[5]
        if rx >= x1 - 2:
            col = cha[4] if rx % 2 == 0 else cha[3]
        c.px(rx, y0, col)
        c.px(rx, y0 + 1, cha[3] if rx % 2 == 0 else cha[2])
    # Side braided rope ears
    c.rect(x0 - 2, y0 + 1, x0 - 1, y0 + 2, cha[2])
    c.px(x0 - 2, y0 + 1, stw[4])
    c.rect(x1 + 1, y0 + 1, x1 + 2, y0 + 2, cha[1])
    c.px(x1 + 1, y0 + 1, cha[4])

    # Woven basket body below rim (y0+2 .. y1)
    for y in range(y0 + 2, y1 + 1):
        inward = 1 if y >= y1 - 2 else 0
        lx = x0 + inward
        rx = x1 - inward
        c.px(lx, y, cha[1])
        c.px(rx, y, cha[0])
        if y == y1:
            c.hline(lx, rx, y, cha[1])
            continue
        for x in range(lx + 1, rx):
            # Left-to-right cylindrical shading + alternating horizontal wicker weave
            rel = (x - lx) / max(1, rx - lx)
            weave_hi = ((x + y) % 2 == 0)
            if rel < 0.35:
                col = cha[6] if weave_hi else aka[5]
            elif rel < 0.72:
                col = cha[5] if weave_hi else cha[3]
            else:
                col = cha[3] if weave_hi else cha[2]
            c.px(x, y, col)


def make_lv_sheep_p() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    red = R["red"]
    whi = R["white"]
    cwh = R["coolwhite"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(3, 28, 26, 29, sol[0])
    c.ellipse(39.0, 26.5, 7.0, 2.0, sol[0])
    c.ellipse(32.5, 29.0, 7.0, 2.0, sol[0])

    # --- Left: Slatted Timber Farmyard Shearing Bench (x=2..26, y=9..28) ---
    # Bench legs & lower stretcher frame (y=19..28)
    # Lower horizontal stretcher rail (x=6..22, y=25..26)
    c.rect(6, 25, 22, 26, dkw[1])
    c.hline(6, 22, 25, wod[4])
    # Left & Right sturdy timber legs
    for lx0 in (3, 22):
        c.rect(lx0, 19, lx0 + 3, 28, dkw[1])
        c.vline(lx0 + 1, 20, 27, ced[4])
        c.vline(lx0 + 2, 20, 27, wod[3])
    # Diagonal corner knee-braces
    c.line(7, 23, 9, 20, wod[3])
    c.line(7, 22, 8, 20, ced[4])
    c.line(21, 23, 19, 20, wod[2])

    # 3/4 Slatted Wooden Bench Top (x=2..26, y=9..19 -> 10px deep 3/4 top plane!)
    c.rect(2, 9, 26, 20, dkw[1])
    # 4 horizontal seasoned pine slats with 1px dark gaps
    for sy in (10, 12, 14, 16):
        c.hline(3, 25, sy, ced[5] if sy in (10, 16) else flw[4])
        c.hline(3, 25, sy + 1, dkw[1] if sy < 16 else ced[4])
    # End batten cleats on left & right of bench top
    c.rect(3, 10, 4, 17, ced[4])
    c.vline(3, 10, 17, ced[5])
    c.rect(24, 10, 25, 17, ced[3])
    # Bright sunlit front edge of bench top (y=18) & front apron board (y=19)
    c.hline(3, 25, 18, ced[6])
    c.hline(3, 25, 19, wod[3])
    c.px(5, 19, ibu[5])
    c.px(23, 19, ibu[5])

    # Freshly shorn fluffy white wool tuft resting on left half of bench (x=5..14, y=7..15)
    draw_wool_cloud(
        c,
        [
            (8.0, 11.5, 3.0, 2.2),
            (11.5, 11.8, 2.8, 2.0),
            (9.8, 9.5, 2.6, 2.0),
        ],
    )

    # Classic steel bow-spring hand sheep-shears on right half of bench (x=16..24, y=11..16)
    # Dark steel bow-spring loop at right (x=21..24, y=12..14)
    c.rect(21, 12, 24, 14, kur[1])
    c.px(22, 12, red[4])  # red leather grip wrap
    c.px(23, 13, stl[4])
    c.px(22, 14, red[3])
    # Twin gleaming silver shear blades pointing left (x=16..20, y=11..15)
    c.line(16, 12, 20, 12, ibu[7])
    c.px(17, 12, whi[6])
    c.line(17, 13, 20, 13, stl[2])
    c.line(16, 15, 20, 14, ibu[6])
    c.px(18, 15, stl[2])

    # Tiny stray wool puffs on ground beneath bench
    c.rect(13, 28, 15, 29, cwh[3])
    c.px(13, 28, whi[6])

    # --- Right: Pair of Wicker Baskets Overflowing with Fluffy White Wool ---
    # 1) Rear-Right Tall Wicker Basket (x=33..45, y=5..26)
    draw_wicker_body(c, x0=33, y0=15, x1=44, y1=26)
    draw_wool_cloud(
        c,
        [
            (35.5, 12.5, 3.0, 2.4),
            (39.0, 12.8, 3.2, 2.4),
            (42.2, 12.5, 2.8, 2.3),
            (37.0, 9.5, 3.2, 2.5),
            (40.8, 9.8, 3.0, 2.4),
            (38.8, 7.5, 2.6, 2.0),
        ],
    )

    # 2) Front-Center Overlapping Wicker Basket (x=26..37, y=13..29)
    draw_wicker_body(c, x0=26, y0=21, x1=37, y1=29)
    draw_wool_cloud(
        c,
        [
            (28.5, 19.0, 2.8, 2.2),
            (32.0, 19.2, 3.2, 2.3),
            (35.2, 18.8, 2.6, 2.1),
            (30.2, 16.5, 2.9, 2.2),
            (33.5, 16.8, 2.7, 2.1),
        ],
    )
    # Little wool curl spilling over the front rim of the lower basket
    c.rect(30, 21, 32, 22, whi[5])
    c.px(30, 21, whi[6])
    c.px(32, 22, cwh[3])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-lv-nest-bx (3x2 = 48x32, Class A)
# 닭장 산란함 나무 상자·달걀 바구니
# Row of straw-lined wooden hen nesting boxes holding speckled white and brown eggs.
# ---------------------------------------------------------------------------
def draw_egg(c: Canvas, x: int, y: int, kind: str) -> None:
    """Draw a plump 3x3 speckled farm egg nestled in straw."""
    whi = R["white"]
    cre = R["cream"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    stw = R["straw"]

    if kind == "white":
        c.rect(x, y, x + 2, y + 2, cre[4])
        c.px(x, y, whi[6])
        c.px(x + 1, y, whi[6])
        c.px(x, y + 1, whi[5])
        c.px(x + 1, y + 1, stw[3])  # delicate speckle
        c.px(x + 2, y + 2, cre[2])
    elif kind == "brown":
        c.rect(x, y, x + 2, y + 2, cha[5])
        c.px(x, y, aka[6])
        c.px(x + 1, y, aka[5])
        c.px(x + 1, y + 1, cha[3])  # dark brown speckle
        c.px(x + 2, y + 1, cha[4])
        c.px(x + 2, y + 2, cha[2])
    else:  # "tan" speckled
        c.rect(x, y, x + 2, y + 2, org[4])
        c.px(x, y, yel[5])
        c.px(x + 1, y, org[5])
        c.px(x + 1, y + 1, aka[4])  # russet speckle
        c.px(x + 2, y + 2, cha[3])


def make_lv_nest_bx() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    stw = R["straw"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 28, 36, 29, sol[0])
    c.ellipse(42.0, 28.5, 4.8, 1.8, sol[0])

    # --- Main 3-Compartment Wooden Hen Nesting Box (x=2..36, y=3..28) ---
    # Support legs at bottom (x=4..6, x=18..20, x=32..34, y=23..28)
    for lx in (4, 18, 32):
        c.rect(lx, 23, lx + 2, 28, dkw[1])
        c.vline(lx + 1, 24, 27, wod[3])

    # 1) 3/4 Sloped Russet-Cedar Plank Roof (x=2..36, y=3..11 -> 9px deep roof plane!)
    c.rect(2, 3, 36, 12, aka[0])
    # Timber ridge cap (y=3..4)
    c.hline(3, 35, 3, ced[5])
    c.hline(3, 35, 4, ced[6])
    # 3 overlapping horizontal roof board courses (y=5..10)
    for cy, hi_c, lo_c in [(5, aka[6], aka[5]), (7, aka[5], aka[4]), (9, aka[5], aka[3])]:
        c.hline(3, 35, cy, hi_c)
        c.hline(3, 35, cy + 1, lo_c)
    # Subtle vertical roof board joints
    for jx in (11, 20, 29):
        c.vline(jx, 5, 10, aka[2])
        c.px(jx + 1, 5, aka[7])
    # Crisp sunlit front cedar eave board (y=11) & under-eave shadow (y=12)
    c.hline(3, 35, 11, ced[6])
    c.hline(2, 36, 12, dkw[0])

    # 2) 3 Open Nesting Cubbies & Timber Partition Dividers (x=3..35, y=13..23)
    c.rect(3, 13, 35, 23, dkw[1])
    # Vertical partition walls (x=3..4, 13..14, 24..25, 34..35)
    for px0 in (3, 13, 24, 34):
        c.vline(px0, 13, 21, ced[4])
        c.vline(px0 + 1, 13, 21, wod[2])

    # Inside the 3 cubbies: (5..12), (15..23), (26..33)
    cubbies = [
        (5, 12, [(6, 17, "white"), (9, 17, "brown")]),
        (15, 23, [(18, 16, "tan"), (16, 17, "white"), (20, 17, "brown")]),
        (26, 33, [(27, 17, "tan"), (30, 17, "white")]),
    ]
    for cx0, cx1, eggs in cubbies:
        # Cozy dark back wall inside cubby (y=13..16)
        c.rect(cx0, 13, cx1, 16, dkw[0])
        c.hline(cx0, cx1, 16, dkw[2])
        # Bowl-shaped golden straw nest (y=16..20)
        c.rect(cx0, 17, cx1, 20, cha[5])
        c.px(cx0, 16, yel[4])
        c.px(cx1, 16, cha[6])
        c.hline(cx0 + 1, cx1 - 1, 19, yel[4])
        c.hline(cx0, cx1, 20, cha[6])
        c.px(cx0 + 2, 20, yel[5])
        c.px(cx1 - 2, 20, stw[4])
        # Draw speckled eggs nestled inside the straw!
        for ex, ey, ekind in eggs:
            draw_egg(c, ex, ey, ekind)
        # Front straw wisps tucked around eggs at y=19..20
        c.px(cx0 + 1, 19, yel[5])
        c.px(cx1 - 1, 19, cha[6])

    # Front Wooden Retaining Lip Board keeping straw & eggs inside (y=21..23)
    c.hline(3, 35, 21, ced[5])
    c.hline(3, 35, 22, wod[3])
    c.hline(3, 35, 23, dkw[1])
    # Stray golden straw wisps spilling over front lip board
    for wx, wy, wcol in [
        (8, 21, yel[5]), (9, 22, cha[6]), (19, 21, yel[4]), (18, 22, yel[5]),
        (29, 21, cha[6]), (30, 22, yel[4]),
    ]:
        c.px(wx, wy, wcol)

    # 3) Projecting Front Wooden Hen Landing Perch Rail (x=2..36, y=25..26)
    for bx in (5, 19, 33):
        c.px(bx, 24, wod[2])
    c.rect(2, 25, 36, 26, dkw[1])
    c.hline(3, 35, 25, ced[6])

    # --- Right: Round Woven Wicker Egg-Gathering Basket (x=37..46, y=15..29) ---
    # Arched braided wicker carry handle (x=39..44, y=15..19)
    c.rect(39, 15, 44, 16, cha[2])
    c.hline(40, 43, 15, cha[6])
    c.vline(39, 16, 19, cha[5])
    c.vline(38, 17, 19, cha[1])
    c.vline(44, 16, 19, cha[4])
    c.vline(45, 17, 19, cha[1])

    # Straw & gathered eggs brimming in basket top (x=38..45, y=19..22)
    c.rect(38, 19, 45, 22, cha[5])
    c.px(38, 20, yel[5])
    c.px(45, 20, yel[4])
    draw_egg(c, 39, 18, "white")
    draw_egg(c, 42, 18, "brown")
    c.px(41, 20, R["orange"][5])

    # Woven wicker basket bowl (x=38..45, y=21..28)
    draw_wicker_body(c, x0=38, y0=21, x1=45, y1=28)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-lv-horse-s (2x2 = 32x32, Class A)
# 마구간 가죽 말안장·편자 거치대
# Timber saddle horse supporting a brown leather western saddle and coiled lasso.
# ---------------------------------------------------------------------------
def make_lv_horse_s() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    whi = R["white"]
    tea = R["teal"]
    yel = R["yellow"]
    stw = R["straw"]
    stl = R["steel"]
    ibu = R["ibushi"]
    sol = R["soil"]

    # Ground contact shadow
    c.rect(4, 28, 28, 29, sol[0])
    c.hline(6, 26, 30, sol[1])

    # --- Timber A-Frame Saddle Horse Trestle (x=2..28, y=9..29) ---
    # Lower slatted accessory shelf between legs (x=6..24, y=24..27)
    c.rect(6, 24, 24, 27, dkw[1])
    c.hline(7, 23, 25, ced[4])
    c.hline(7, 23, 26, wod[3])

    # Spare forged-iron horseshoe resting on lower shelf (x=18..22, y=23..26)
    c.rect(18, 23, 22, 26, stl[1])
    c.hline(19, 21, 23, ibu[6])
    c.px(18, 24, ibu[5])
    c.px(22, 24, stl[4])
    c.px(19, 25, ced[3])
    c.px(20, 25, ced[3])

    # Left A-Frame Timber Gable Legs (x=2..9, y=11..29)
    c.line(3, 28, 7, 12, dkw[1])
    c.line(4, 28, 8, 12, ced[5])
    c.line(5, 28, 8, 13, wod[3])
    c.line(9, 28, 7, 13, dkw[1])
    c.line(8, 28, 7, 14, wod[3])
    c.hline(4, 8, 22, ced[4])
    c.hline(4, 8, 23, dkw[1])

    # Iconic U-shaped Forged Iron Horseshoe ("편자") mounted on front-left A-frame (x=4..8, y=16..20)
    c.vline(4, 16, 19, ibu[6])
    c.vline(8, 16, 19, stl[4])
    c.hline(5, 7, 20, ibu[5])
    c.px(4, 16, whi[6])
    c.px(8, 16, ibu[5])
    c.px(5, 19, stl[1])
    c.px(7, 19, stl[1])

    # Right A-Frame Timber Gable Legs & Lasso Peg (x=21..28, y=9..29)
    c.line(23, 12, 27, 28, dkw[1])
    c.line(23, 13, 26, 28, wod[3])
    c.line(22, 28, 23, 14, dkw[1])
    c.rect(23, 9, 27, 11, dkw[1])
    c.hline(24, 26, 10, ced[5])  # projecting wooden lasso peg

    # --- Colorful Woven Western Saddle Blanket under Saddle (x=6..23, y=11..20) ---
    c.rect(6, 11, 23, 19, red[1])
    c.rect(7, 12, 22, 18, red[3])
    # Southwestern cream & teal striped border along left & bottom blanket edge
    c.vline(7, 12, 18, whi[5])
    c.vline(8, 12, 18, tea[4])
    c.hline(7, 22, 17, whi[6])
    c.hline(7, 22, 18, tea[3])
    c.px(7, 15, yel[5])
    c.px(11, 18, yel[4])
    c.px(19, 18, yel[4])

    # --- Rich Brown Leather Western Saddle (x=7..22, y=4..25) ---
    # 1) 3/4 Saddle Top Plane: Horn, Pommel Swell, Deep Contoured Seat & Raised Cantle (y=4..11)
    # Pommel swell & proud western saddle horn at front-left (x=8..12, y=4..10)
    c.rect(8, 6, 12, 10, cha[0])
    c.rect(9, 4, 11, 6, cha[1])
    c.hline(9, 10, 4, aka[7])     # gleaming saddle horn cap
    c.px(9, 5, aka[6])
    c.px(10, 5, cha[5])
    c.rect(9, 7, 11, 9, aka[5])
    c.px(9, 7, aka[6])

    # Deep contoured oiled-leather seat (x=12..18, y=6..11)
    c.rect(12, 6, 18, 11, cha[1])
    c.rect(12, 7, 18, 10, aka[3])
    c.hline(13, 17, 8, cha[3])
    c.hline(13, 17, 10, aka[5])   # sunlit front edge of seat roll

    # Raised curved cantle back rim at rear-right (x=18..22, y=5..10)
    c.rect(18, 5, 22, 10, cha[0])
    c.rect(19, 6, 21, 9, aka[5])
    c.hline(19, 20, 6, aka[6])
    c.px(21, 8, cha[4])

    # 2) Tooling Leather Skirt, Scalloped Jockey & Brass Conchos (x=9..21, y=11..17)
    c.rect(9, 11, 21, 16, cha[0])
    c.rect(10, 11, 20, 15, cha[5])
    c.hline(10, 19, 11, aka[6])
    c.rect(11, 13, 19, 15, aka[4])
    # Two gleaming brass concho rosettes + leather strings
    c.px(10, 12, yel[5])
    c.px(10, 14, cha[3])
    c.px(19, 12, yel[5])
    c.px(19, 14, cha[2])

    # 3) Hanging Leather Fender & Hooded Western Stirrup (x=13..16, y=14..25)
    c.rect(13, 14, 16, 20, cha[1])
    c.vline(14, 14, 20, aka[5])
    c.vline(15, 14, 20, cha[4])
    # Stirrup loop at bottom (y=21..25)
    c.rect(12, 21, 17, 25, cha[0])
    c.hline(13, 16, 21, ibu[6])   # metal stirrup bolt bar
    c.vline(13, 22, 24, cha[5])
    c.vline(16, 22, 24, cha[4])
    c.hline(13, 16, 24, cha[5])
    c.rect(14, 22, 15, 23, dkw[1])  # open stirrup foot pocket

    # --- Coiled Golden-Tan Hemp Lasso Hung on Right Peg (x=21..29, y=11..21) ---
    c.ellipse(25.0, 16.0, 4.2, 5.2, stw[1])
    c.ellipse(25.0, 16.0, 3.4, 4.3, yel[4])
    c.ellipse(24.7, 15.7, 2.8, 3.6, yel[5])
    # Inner coil separation ring & hollow center showing timber behind
    c.ellipse(25.2, 16.2, 2.0, 2.7, cha[4])
    c.rect(24, 15, 26, 17, wod[2])
    c.px(25, 11, yel[5])  # top loop over wooden peg
    c.px(22, 20, stw[4])  # loose rope tail end
    c.px(22, 21, yel[4])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-lv-water-t (3x2 = 48x32, Class A)
# 목장 대형 원목 가축 급수 물구유
# Iron-banded timber ranch water trough brimming with cool reflective blue water.
# ---------------------------------------------------------------------------
def make_lv_water_t() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    blu = R["blue"]
    tea = R["teal"]
    whi = R["white"]
    cha = R["cha"]
    mos = R["moss"]
    pav = R["pavement"]
    stn = R["stone"]

    # Ground contact shadow & damp splash stones
    c.rect(4, 27, 45, 29, pav[0])
    c.hline(6, 43, 30, pav[1])
    c.px(13, 29, stn[3])
    c.px(14, 29, gls[4])  # wet splash glint on ground stone
    c.px(34, 29, stn[2])

    # Cross-timber sleeper skids under left & right ends (y=26..29)
    for sx0 in (5, 38):
        c.rect(sx0, 26, sx0 + 4, 29, dkw[0])
        c.rect(sx0 + 1, 27, sx0 + 3, 28, wod[3])

    # --- Main Heavy Timber Water Trough (x=2..45, y=6..27) ---
    c.rect(2, 6, 45, 27, dkw[0])

    # 1) 3/4 Thick Timber Top Rim & Brimming Cool Reflective Blue Water (y=6..17 -> 12px top plane!)
    # Rear plank top rim (y=7..8) & side end plank tops (x=3..5, x=42..44)
    c.rect(3, 7, 44, 17, ced[4])
    c.hline(3, 44, 7, ced[5])
    c.vline(3, 7, 17, ced[5])
    c.vline(44, 7, 17, wod[4])
    # Plank end-grain joints on thick timber rim
    for jx in (14, 26, 36):
        c.vline(jx, 7, 8, wod[3])
        c.vline(jx, 16, 17, wod[3])

    # Shaded inner wet wood wall above waterline (x=6..41, y=8..9)
    c.rect(6, 8, 41, 9, dkw[1])
    c.hline(6, 41, 8, wod[2])

    # Brimming Cool Reflective Blue Water Surface (x=6..41, y=9..15 -> 36x7px gleaming water!)
    c.hline(6, 41, 9, blu[1])
    c.hline(6, 41, 10, blu[2])
    c.hline(6, 41, 11, gls[3])
    c.hline(6, 41, 12, blu[3])
    c.hline(6, 41, 13, gls[4])
    c.hline(6, 41, 14, blu[4])
    c.hline(6, 41, 15, gls[5])
    # Subtle aqua-teal depth pockets at right & rear corners
    c.rect(36, 10, 41, 12, tea[2])
    c.rect(6, 10, 9, 11, blu[1])

    # Concentric water ripple ring around left inflow drop (cx=11, cy=12)
    c.hline(9, 13, 11, gls[5])
    c.hline(9, 13, 13, gls[6])
    c.px(8, 12, gls[5])
    c.px(14, 12, gls[5])
    c.px(11, 12, whi[6])

    # Diagonal sky-reflection specular streaks across trough water
    c.hline(19, 24, 11, gls[5])
    c.hline(20, 22, 11, whi[6])
    c.hline(23, 28, 13, gls[6])
    c.px(25, 13, whi[6])
    c.hline(32, 37, 14, gls[6])
    c.hline(33, 35, 14, whi[6])

    # Thick Front Timber Rim Top (y=16..17)
    c.hline(3, 44, 16, ced[5])
    c.hline(3, 44, 17, ced[6])  # bright sunlit front timber lip
    # Wet dark splash spot on front wooden rim
    c.hline(10, 13, 16, wod[4])

    # Rear-Left Iron Standpipe & Brass Gooseneck Water Tap feeding trough (x=6..11, y=2..9)
    c.rect(6, 2, 8, 8, stl[1])
    c.vline(7, 3, 8, ibu[5])
    c.rect(8, 2, 11, 4, cha[2])
    c.hline(8, 10, 3, cha[6])   # brass spigot arm
    c.px(9, 2, cha[7])          # brass valve top
    c.px(11, 4, cha[5])         # downward brass nozzle
    c.px(11, 5, stl[1])
    c.px(11, 7, whi[6])         # falling crystal water drop
    c.px(11, 8, gls[5])

    # 2) Front Timber Plank Wall & Heavy Forged Iron Tension Bands (y=18..26)
    c.rect(3, 18, 44, 21, wod[4])
    c.hline(3, 44, 18, flw[4])
    c.hline(3, 44, 22, dkw[1])  # horizontal plank seam
    c.rect(3, 23, 44, 26, wod[2])
    c.hline(3, 44, 23, wod[3])

    # Damp green moss touches along wet lower wood corners
    for mx, my, mcol in [(6, 25, mos[2]), (7, 26, mos[3]), (8, 26, mos[2]), (40, 26, mos[2]), (41, 25, mos[3])]:
        c.px(mx, my, mcol)

    # Heavy forged black-iron corner clamps (x=2..4, x=43..45) & 2 central iron straps (x=16..17, x=30..31)
    for bx0, bw in [(2, 3), (16, 2), (30, 2), (43, 3)]:
        # Wrap over front rim (y=16..17) and rear rim (y=6..8)
        if bx0 in (16, 30):
            c.rect(bx0, 6, bx0 + bw - 1, 8, kur[1])
            c.px(bx0, 7, stl[4])
        c.rect(bx0, 16, bx0 + bw - 1, 27, kur[1])
        c.vline(bx0, 16, 26, stl[3])
        c.px(bx0, 16, ibu[5])
        # Gleaming iron bolt rivets
        c.px(bx0 + (1 if bw == 3 else 0), 19, ibu[6])
        c.px(bx0 + (1 if bw == 3 else 0), 24, ibu[5])

    # Small brass drain bung plug on lower right front plank (x=37..38, y=24..25)
    c.rect(37, 24, 38, 25, cha[2])
    c.px(37, 24, cha[6])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-lv-bale-sq (3x2 = 48x32, Class A)
# 사각 압축 황금 건초 더미 (3단)
# Neat pyramid of twine-tied rectangular golden straw bales for barn storage.
# ---------------------------------------------------------------------------
def draw_straw_bale(c: Canvas, x0: int, y0: int, w: int, top_h: int, front_h: int, seed: int) -> None:
    """Draw one 3/4 rectangular golden straw bale with sunlit top, fibrous front, and twin twine cords."""
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    stw = R["straw"]
    wod = R["wood"]

    x1 = x0 + w - 1
    y_split = y0 + top_h
    y1 = y_split + front_h - 1

    # Outer warm umber/golden-brown straw contour
    c.rect(x0, y0, x1, y1, cha[1])

    # 1) 3/4 Flat Sunlit Golden Top Plane (y0+1 .. y_split-1)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y_split - 1, yel[4])
    c.hline(x0 + 1, x1 - 1, y0 + 1, cha[6])  # rear bevel
    c.hline(x0 + 1, x1 - 1, y_split - 1, yel[5])  # crisp sunlit front top edge!
    # Compressed horizontal straw streaks across top plane
    for ty in range(y0 + 2, y_split - 1):
        for tx in range(x0 + 2, x1 - 1):
            hval = (tx * 3 + ty * 5 + seed) % 7
            if hval == 0:
                c.px(tx, ty, yel[5])
            elif hval == 1:
                c.px(tx, ty, cha[6])
            elif hval == 2:
                c.px(tx, ty, stw[4])

    # 2) Textured Front Cut-Straw Elevation (y_split .. y1-1)
    c.rect(x0 + 1, y_split, x1 - 1, y1 - 1, cha[5])
    for fy in range(y_split, y1):
        for fx in range(x0 + 1, x1):
            rel_x = (fx - x0) / max(1, w - 1)
            hval = (fx * 5 + fy * 7 + seed * 3) % 9
            if rel_x > 0.82 or fy == y1 - 1:
                col = cha[3] if hval % 2 == 0 else cha[4]
            elif hval in (0, 1):
                col = yel[4]
            elif hval == 2:
                col = cha[6]
            elif hval == 3:
                col = org[4]
            elif hval == 4:
                col = cha[4]
            else:
                col = cha[5]
            c.px(fx, fy, col)
    # Left sunlit vertical edge highlight on front face
    c.vline(x0 + 1, y_split, y1 - 2, cha[6])
    c.px(x0 + 1, y_split, yel[5])

    # 3) Twin Cinched Sisal Twine Cords wrapping across 3/4 top and down front face
    t1 = x0 + max(3, w // 3 - 1)
    t2 = x0 + min(w - 4, (2 * w) // 3)
    for tx in (t1, t2):
        # Cinch notch at rear & bottom
        c.px(tx, y0, cha[2])
        c.vline(tx, y0 + 1, y_split - 1, wod[2])      # twine across top plane
        c.px(tx, y_split - 1, stw[3])                 # twine catching front edge light
        c.vline(tx, y_split, y1 - 1, wod[1])          # twine down front face
        c.px(tx - 1, y_split + 2, yel[4])             # straw puffing beside tight twine
        c.px(tx + 1, y_split + 1, cha[3])

    # Prickly fibrous 1px straw wisps poking from sides
    c.px(x0, y_split + 1, cha[5])
    c.px(x1, y_split + 2, cha[4])


def make_lv_bale_sq() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sol = R["soil"]
    cha = R["cha"]
    yel = R["yellow"]

    # Ground contact shadow under bottom row
    c.rect(4, 29, 46, 30, sol[0])

    # --- Tier 1 (Bottom Row: 3 Rectangular Golden Bales across x=2..45, y=17..29) ---
    draw_straw_bale(c, x0=2, y0=17, w=14, top_h=5, front_h=8, seed=1)
    draw_straw_bale(c, x0=32, y0=17, w=14, top_h=5, front_h=8, seed=3)
    # Center bottom bale stepped 1px forward for natural stacked depth
    draw_straw_bale(c, x0=16, y0=18, w=16, top_h=4, front_h=8, seed=2)

    # 1px drop shadow cast by Tier 2 onto Tier 1 tops
    c.hline(9, 39, 21, cha[1])

    # --- Tier 2 (Middle Row: 2 Rectangular Golden Bales across x=9..38, y=9..20) ---
    draw_straw_bale(c, x0=9, y0=9, w=15, top_h=5, front_h=7, seed=4)
    draw_straw_bale(c, x0=24, y0=9, w=15, top_h=5, front_h=7, seed=5)

    # 1px drop shadow cast by Tier 3 onto Tier 2 tops
    c.hline(16, 32, 13, cha[1])

    # --- Tier 3 (Top Crown: 1 Hero Rectangular Golden Bale at x=16..31, y=1..12) ---
    draw_straw_bale(c, x0=16, y0=1, w=16, top_h=5, front_h=7, seed=6)

    # Loose golden straw stalks scattered at barn floor base
    c.line(1, 28, 3, 29, yel[4])
    c.line(13, 30, 16, 30, cha[6])
    c.px(14, 30, yel[5])
    c.line(44, 29, 46, 28, cha[6])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-lv-duck-hs (2x2 = 32x32, Class A)
# 연못가 아담한 흰 오리 집·경사로
# Cute white-painted floating wooden duck house with little plank ramp.
# ---------------------------------------------------------------------------
def make_lv_duck_hs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    brk = R["brick"]
    rft = R["rooftile"]
    ced = R["cedar"]
    wod = R["wood"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    til = R["tile"]
    gls = R["glass"]
    tea = R["teal"]
    yel = R["yellow"]
    cha = R["cha"]
    stl = R["steel"]

    # Gentle pond-water reflection & floating ripple collar around pontoon base (x=1..30, y=24..30)
    c.ellipse(16.0, 26.2, 14.5, 3.6, tea[1])
    c.ellipse(16.0, 26.0, 13.5, 3.0, gls[3])
    # Sparkling white/aqua water ripples lapping around the floating raft
    for rx, ry, rcol in [
        (2, 26, gls[5]), (3, 26, whi[6]), (4, 27, gls[5]),
        (27, 27, gls[5]), (28, 26, whi[6]), (29, 26, gls[4]),
        (6, 28, gls[5]), (7, 28, gls[6]), (23, 28, gls[5]), (24, 28, gls[6]),
    ]:
        c.px(rx, ry, rcol)

    # --- Floating Cedar Pontoon Raft Platform (x=3..28, y=19..26) ---
    c.rect(3, 19, 28, 26, dkw[1])
    # 3/4 Wooden Deck Surface visible around cabin (y=20..23)
    c.rect(4, 20, 27, 23, ced[4])
    c.hline(4, 27, 20, ced[5])
    c.hline(4, 27, 23, ced[5])
    for dx in (8, 12, 19, 23):
        c.vline(dx, 20, 23, wod[3])
    # Front cedar float log & pontoon end caps (y=24..25)
    c.rect(4, 24, 27, 25, wod[3])
    c.hline(4, 27, 24, flw[4])
    # Round buoyancy log ends at left & right corners
    c.rect(4, 24, 6, 25, ced[5])
    c.px(5, 24, stl[4])
    c.rect(25, 24, 27, 25, ced[4])
    c.px(26, 24, stl[3])

    # --- Cute White-Painted Wooden Duck House Cabin (x=4..27, y=2..23) ---
    # 1) 3/4 Pitched Cottage Terracotta Shingle Roof with Crisp White Trim (x=4..27, y=2..12 -> 11px roof!)
    c.rect(4, 2, 27, 11, brk[1])
    # White-painted wooden ridge cap (y=2..3)
    c.hline(5, 26, 2, cwh[3])
    c.hline(5, 26, 3, whi[6])
    # 3 scalloped warm terracotta shingle courses on 3/4 roof slope (y=4..10)
    for ry, c_hi, c_mid, c_sh in [
        (4, brk[6], brk[5], brk[3]),
        (6, brk[5], brk[4], brk[2]),
        (8, rft[4], brk[4], brk[2]),
    ]:
        c.hline(5, 26, ry, c_hi)
        c.hline(5, 26, ry + 1, c_mid)
        # Scalloped shingle notches every 3px + gentle right-side shading
        for sx in range(6, 26):
            if sx >= 21 and c.buf[ry, sx, 3] == 255:
                c.px(sx, ry, c_mid)
            if (sx + ry) % 3 == 0:
                c.px(sx, ry + 1, c_sh)
    c.hline(5, 26, 10, brk[2])

    # Crisp white-painted wooden eave fascia & side bargeboards
    c.vline(4, 3, 11, whi[6])
    c.vline(27, 3, 11, cwh[3])
    c.hline(4, 27, 11, whi[6])
    c.hline(5, 26, 12, cwh[1])  # 1px eave overhang shadow onto white wall

    # 2) White-Painted Clapboard Cabin Walls (x=6..25, y=13..23)
    c.rect(6, 12, 25, 23, con[1])  # soft cool-slate material contour
    c.rect(7, 13, 24, 22, whi[5])
    c.vline(7, 13, 22, whi[6])     # sunlit left corner trim
    c.vline(24, 13, 22, cwh[3])    # shaded right corner trim
    # Horizontal white clapboard lap lines
    for cy in (15, 18, 21):
        c.hline(8, 23, cy, cwh[3])
        c.hline(8, 22, cy + 1, whi[6])

    # Tiny gable ventilation cutout above door (x=15..16, y=13..14)
    c.rect(15, 13, 16, 14, dkw[2])

    # Cute pastel slate-blue mini window shutter on left wall (x=8..10, y=16..19)
    c.rect(8, 16, 10, 19, til[2])
    c.rect(8, 16, 9, 18, til[5])
    c.px(8, 16, whi[6])

    # Cozy Arched Duck Entrance Doorway centered at x=12..19, y=15..22
    c.rect(12, 16, 19, 22, ced[3])
    c.hline(13, 18, 15, ced[5])
    c.rect(13, 16, 18, 22, dkw[0])  # warm dark interior
    c.px(13, 16, ced[4])
    c.px(18, 16, ced[3])
    # Cozy golden straw nest peeking inside bottom of duck doorway!
    c.hline(13, 18, 21, cha[6])
    c.hline(14, 17, 22, yel[4])
    c.px(14, 21, yel[5])
    c.px(16, 21, yel[5])

    # --- Little Slatted Wooden Plank Duck Ramp sloping into pond (x=11..20, y=22..30) ---
    c.rect(11, 22, 20, 29, dkw[1])
    c.rect(12, 22, 19, 29, ced[4])
    c.vline(12, 22, 29, ced[5])  # sunlit left ramp rail
    c.vline(19, 22, 29, wod[3])  # shaded right ramp rail
    # Tiny horizontal anti-slip duck-foot cleats across ramp
    for ry in (23, 25, 27):
        c.hline(13, 18, ry, ced[6])
        c.hline(13, 18, ry + 1, flw[3])
    # Submerged ramp toe & sparkling pond water lapping over bottom edge (y=29..30)
    c.hline(12, 19, 29, tea[3])
    c.hline(11, 20, 30, gls[5])
    c.px(13, 30, whi[6])
    c.px(17, 30, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-lv-hay-dc (2x2 = 32x32, Class C, decal=true)
# 외양간 바닥 흩어진 황금 건초(바닥)
# Walkable barn floor decal of scattered bright golden straw wisps.
# STRICT DECAL: Lies completely flat on ground — no vertical box wall, no cast drop shadow.
# ---------------------------------------------------------------------------
def make_lv_hay_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stw = R["straw"]
    yel = R["yellow"]
    cha = R["cha"]
    org = R["orange"]

    # 1) Organic irregular under-layer straw scatter mat (calm contrast, transparent edges)
    under_patches = [
        (13.0, 15.0, 7.5, 5.5, stw[1]),
        (17.5, 13.5, 5.5, 4.2, yel[1]),
        (10.5, 17.5, 5.2, 3.8, stw[1]),
        (13.5, 15.0, 6.2, 4.4, stw[2]),
        (17.0, 13.8, 4.4, 3.2, yel[2]),
    ]
    for cx, cy, rx, ry, col in under_patches:
        c.ellipse(cx, cy, rx, ry, col)

    # Carve organic floor peek notches around perimeter so silhouette is wispy, never an oval blob
    for nx, ny in [
        (6, 12), (7, 12), (6, 13), (21, 10), (22, 11), (22, 16), (21, 17),
        (14, 9), (15, 20), (8, 21), (18, 19),
    ]:
        c.px(nx, ny, None)

    # 2) Mid-layer criss-crossing golden-tan straw stems across main patch
    mid_stalks = [
        (5, 14, 15, 11, stw[3]),
        (7, 18, 19, 13, yel[3]),
        (8, 11, 20, 16, cha[5]),
        (6, 16, 16, 20, stw[3]),
        (12, 9, 22, 14, yel[3]),
        (11, 21, 21, 15, cha[5]),
        (9, 13, 17, 19, stw[4]),
    ]
    for x0, y0, x1, y1, col in mid_stalks:
        c.line(x0, y0, x1, y1, col)

    # 3) Sunlit top-layer bright golden straw wisps & tiny wheat/oat seed heads
    top_stalks = [
        (7, 15, 16, 12, yel[4]),
        (10, 12, 19, 15, cha[6]),
        (8, 19, 17, 15, yel[4]),
        (12, 10, 18, 17, stw[4]),
        (14, 13, 22, 12, cha[7]),
        (6, 17, 13, 17, yel[5]),
        (11, 15, 16, 19, org[4]),
    ]
    for x0, y0, x1, y1, col in top_stalks:
        c.line(x0, y0, x1, y1, col)

    # Subtle bright golden stem highlights (1-2px glints, calm walkable contrast)
    for hx, hy, hcol in [
        (11, 13, yel[5]), (12, 13, yel[5]), (15, 14, cha[7]),
        (13, 16, yel[5]), (17, 13, yel[5]), (9, 18, stw[5]),
    ]:
        c.px(hx, hy, hcol)

    # 4) Detached smaller scattered straw wisp clusters around barn floor corners
    # Top-right wisp cluster (x=21..29, y=4..8)
    c.line(21, 7, 28, 4, stw[2])
    c.line(22, 7, 27, 5, yel[4])
    c.line(23, 4, 29, 7, cha[5])
    c.px(25, 5, yel[5])

    # Bottom-right wisp cluster (x=20..28, y=23..28)
    c.line(20, 26, 28, 24, stw[2])
    c.line(21, 24, 27, 28, cha[5])
    c.line(22, 26, 27, 25, yel[4])
    c.px(24, 25, yel[5])

    # Top-left & Bottom-left stray straw stems
    c.line(3, 6, 8, 8, stw[2])
    c.line(4, 6, 7, 7, yel[4])
    c.line(3, 25, 9, 23, cha[5])
    c.line(4, 27, 10, 26, stw[3])
    c.px(6, 24, yel[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-lv-cow-st", 3, 2, "Class A", make_lv_cow_st),
    ("fm-w01-lv-milk-cn", 2, 2, "Class A", make_lv_milk_cn),
    ("fm-w01-lv-pig-tr", 3, 2, "Class A", make_lv_pig_tr),
    ("fm-w01-lv-sheep-p", 3, 2, "Class A", make_lv_sheep_p),
    ("fm-w01-lv-nest-bx", 3, 2, "Class A", make_lv_nest_bx),
    ("fm-w01-lv-horse-s", 2, 2, "Class A", make_lv_horse_s),
    ("fm-w01-lv-water-t", 3, 2, "Class A", make_lv_water_t),
    ("fm-w01-lv-bale-sq", 3, 2, "Class A", make_lv_bale_sq),
    ("fm-w01-lv-duck-hs", 2, 2, "Class A", make_lv_duck_hs),
    ("fm-w01-lv-hay-dc", 2, 2, "Class C (decal)", make_lv_hay_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley Crops, Orchard & Greenhouse - Batch fm01_b06 Ranch Barn, Feeders & Livestock Props (4x QA + 1x | farm-valley.json)",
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
        stage_y = y0 + 12 + (204 - sp4.height) // 2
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
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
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
