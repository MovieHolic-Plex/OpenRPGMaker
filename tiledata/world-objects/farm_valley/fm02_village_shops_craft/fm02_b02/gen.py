#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM02 batch fm02_b02.

World: farm_valley / Wave: fm02_village_shops_craft / Batch: fm02_b02
Title: 시골 베이커리·카페·티하우스 소품 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left warm key light;
             Class C decal lies flat and walkable on ground).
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, inner_ratio: float = 0.78) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        r2_in = inner_ratio * inner_ratio
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                d2 = dx * dx + dy * dy
                if r2_in <= d2 <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Small Reusable Prop Micro-Drawers
# ---------------------------------------------------------------------------
def draw_croissant(c: Canvas, x: int, y: int, flip: bool = False) -> None:
    """Draw a tiny 5x3 flaky golden crescent croissant."""
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    # Base crescent body
    c.hline(x + 1, x + 3, y, cha[6])
    c.hline(x, x + 4, y + 1, org[4])
    c.px(x + 2, y, yel[4])
    c.px(x + 1, y + 1, cha[7])
    c.px(x + 3, y + 1, cha[5])
    if not flip:
        c.px(x, y + 2, cha[4])
        c.px(x + 4, y + 2, cha[3])
    else:
        c.px(x + 1, y + 2, cha[4])
        c.px(x + 3, y + 2, cha[3])


def draw_berry_pie(c: Canvas, cx: int, cy: int, berry_col: RGBA, berry_hi: RGBA) -> None:
    """Draw a 6x4 round lattice berry pie in 3/4 view."""
    cha = R["cha"]
    aka = R["aka"]
    c.rect(cx - 2, cy - 1, cx + 3, cy + 1, cha[5])
    c.hline(cx - 1, cx + 2, cy - 2, cha[6])
    c.hline(cx - 1, cx + 2, cy + 2, cha[2])
    # Berry filling + lattice dots
    c.rect(cx - 1, cy - 1, cx + 2, cy, berry_col)
    c.px(cx, cy - 1, cha[7])
    c.px(cx + 1, cy, cha[6])
    c.px(cx - 1, cy, berry_hi)
    c.px(cx + 2, cy - 1, berry_hi)
    # Pie tin rim
    c.hline(cx - 2, cx + 3, cy + 1, aka[4])


def draw_round_loaf(c: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draw a scored golden artisan round boule loaf (w x 4)."""
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    kin = R["kinari"]
    c.hline(x + 1, x + w - 2, y, cha[6])
    c.rect(x, y + 1, x + w - 1, y + 2, cha[5])
    c.hline(x, x + w - 1, y + 3, cha[2])
    # Top-left warm bake highlight + scored flour slash
    c.px(x + 1, y + 1, cha[7])
    c.px(x + 2, y, yel[4])
    c.px(x + 2, y + 1, kin[5])
    if w >= 5:
        c.px(x + 3, y + 1, org[4])
        c.px(x + w - 1, y + 2, cha[3])


# ---------------------------------------------------------------------------
# 1. fm-w02-bak-case.png — 48x32 (3x2, Class A)
# 베이커리 곡면 유리 크루아상·파이 장
# ---------------------------------------------------------------------------
def make_bak_case() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    gls = R["glass"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    blu = R["blue"]
    org = R["orange"]
    stl = R["steel"]

    # Ground contact shadow
    c.hline(4, 45, 30, dwd[0])
    c.hline(5, 44, 29, dwd[0])

    # Top rear wooden service shelf (3/4 top plane: y=2..6, x=4..43)
    c.hline(5, 42, 2, cha[1])
    c.rect(4, 3, 43, 5, cha[6])
    c.hline(5, 42, 3, cha[7])
    c.hline(4, 43, 6, cha[3])
    c.vline(3, 4, 6, cha[1])
    c.vline(44, 4, 6, cha[1])

    # Small bakery props on top rear ledge: paper bag stack (left) & mini chalkboard price sign + tongs (right)
    # Kraft paper bags (x=7..13, y=2..4)
    c.rect(7, 2, 12, 4, org[4])
    c.hline(7, 12, 2, org[5])
    c.hline(7, 12, 5, cha[3])
    # Mini price card stand (x=22..26, y=1..4)
    c.rect(22, 1, 26, 3, dwd[1])
    c.px(23, 2, yel[5])
    c.px(25, 2, whi[5])
    c.hline(22, 26, 4, cha[3])
    # Silver pastry tongs on napkin (x=34..40, y=3..4)
    c.rect(34, 3, 39, 4, crm[5])
    c.hline(35, 40, 3, stl[5])
    c.px(35, 4, stl[4])

    # Curved glass showcase upper chamber (y=6..18, x=3..44)
    # Curved profile steps out from x=4 at y=6 to x=2 at y=12..18
    for y in range(6, 19):
        inset = 2 if y <= 7 else (1 if y <= 9 else 0)
        lx, rx = 2 + inset, 45 - inset
        # Dark warm interior backdrop behind glass
        c.hline(lx + 1, rx - 1, y, gls[2] if y < 10 else wod[2])
        # Curved oak+brass side mullions
        c.px(lx, y, cha[1])
        c.px(rx, y, cha[0])
        c.px(lx + 1, y, cha[5] if y < 13 else cha[4])
        c.px(rx - 1, y, cha[3])

    # Upper glass arch rim
    c.hline(4, 43, 6, cha[2])
    c.hline(5, 42, 7, gls[5])

    # Tier 1 interior wooden pastry shelf (y=11..12, x=5..42)
    c.hline(5, 42, 11, crm[4])  # parchment liner
    c.hline(5, 42, 12, cha[4])
    # Golden croissants lined on upper shelf (y=8..10)
    for cx in (6, 12, 18, 25, 31, 37):
        draw_croissant(c, cx, 8, flip=(cx % 2 == 1))

    # Tier 2 lower pastry deck (y=16..18, x=4..43)
    c.hline(4, 43, 16, crm[3])
    c.hline(4, 43, 17, cha[5])
    # Berry pies and fruit tarts on lower deck (y=13..16)
    draw_berry_pie(c, 8, 15, red[2], red[4])
    draw_berry_pie(c, 16, 15, blu[2], blu[4])
    # Cream strawberry tarts in middle
    for tx in (22, 27):
        c.rect(tx, 14, tx + 3, 15, cha[6])
        c.hline(tx + 1, tx + 2, 13, whi[6])
        c.px(tx + 1, 13, red[3])
        c.px(tx + 2, 14, red[4])
    draw_berry_pie(c, 35, 15, red[3], red[5])
    # Lemon tart on far right
    c.rect(40, 14, 42, 15, cha[6])
    c.hline(40, 42, 13, yel[4])
    c.px(41, 13, yel[5])

    # Curved glass specular reflections (diagonal crisp shine lines across glass front)
    for ox in (9, 23, 36):
        c.line(ox, 8, ox - 3, 14, gls[6])
        c.line(ox + 1, 8, ox - 2, 14, whi[6])
        c.line(ox + 3, 10, ox + 1, 14, gls[5])
    # Subtle glass tint along top & bottom edges of pane
    c.hline(4, 43, 17, gls[4])

    # Brass counter trim rail separating glass & oak base (y=18..19)
    c.hline(2, 45, 18, cha[1])
    c.hline(3, 44, 18, yel[4])
    c.px(3, 18, yel[5])
    c.px(44, 18, yel[2])
    c.hline(2, 45, 19, cha[2])

    # Lower warm oak cabinet front elevation (y=20..29, x=2..45)
    c.rect(3, 20, 44, 27, cha[4])
    c.vline(2, 19, 28, cha[0])
    c.vline(45, 19, 28, dwd[0])
    # Top shadow under brass rail + left sun highlight
    c.hline(3, 44, 20, cha[3])
    c.vline(3, 20, 27, cha[6])
    c.vline(44, 20, 27, cha[2])

    # Three recessed oak wainscoting panels on front
    for px0, px1 in ((6, 16), (19, 28), (31, 41)):
        c.box_outline(px0, 21, px1, 26, cha[2])
        c.rect(px0 + 1, 22, px1 - 1, 25, flw[3])
        c.hline(px0 + 1, px1 - 1, 25, cha[5])
        c.vline(px0 + 1, 22, 25, cha[5])
    # Little brass bakery emblem plaque on center panel
    c.rect(22, 23, 25, 24, yel[4])
    c.px(22, 23, yel[5])

    # Kickboard plinth at bottom (y=28..29)
    c.hline(3, 44, 28, wod[1])
    c.hline(4, 43, 29, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-bak-rack.png — 32x48 (2x3, Class A)
# 제빵실 5단 철제 식힘 빵 트레이 랙
# ---------------------------------------------------------------------------
def make_bak_rack() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    dwd = R["darkwood"]
    asp = R["asphalt"]

    # Ground shadow under wheels & rack base
    c.hline(5, 27, 46, dwd[0])
    c.hline(6, 26, 45, wod_shadow := R["wood"][0])

    # Rear vertical steel posts (inset for 3/4 depth: x=6 and x=25, y=2..41)
    c.vline(6, 2, 41, stl[2])
    c.vline(7, 2, 41, stl[3])
    c.vline(24, 2, 41, stl[1])
    c.vline(25, 2, 41, stl[2])

    # Top horizontal tubular steel frame (3/4 top rectangle: y=2..6, x=4..27)
    c.hline(6, 25, 2, stl[1])
    c.hline(5, 26, 3, stl[5])
    c.line(4, 5, 6, 2, stl[4])
    c.line(27, 5, 25, 2, stl[2])
    c.hline(4, 27, 5, stl[6])
    c.hline(4, 27, 6, stl[2])

    # 5 stacked cooling trays (y_shelf = 8, 15, 22, 29, 36)
    shelf_ys = [8, 15, 22, 29, 36]
    for idx, sy in enumerate(shelf_ys):
        # 3/4 tray deck back->front (sy-2 .. sy+2)
        c.rect(6, sy - 2, 25, sy + 1, ibu[5] if idx == 0 else ibu[4])
        # Parchment paper sheet on tray
        c.rect(7, sy - 1, 24, sy, R["straw"][4])
        # Front steel sheet-pan lip + wire slide rails
        c.hline(5, 26, sy + 1, stl[5])
        c.hline(5, 26, sy + 2, stl[1])
        c.px(5, sy + 1, stl[6])
        c.px(26, sy + 1, stl[3])

        # Freshly baked golden breads on each shelf!
        by = sy - 3
        if idx in (0, 2, 4):
            # 3 plump artisan round boules
            draw_round_loaf(c, 7, by, 5)
            draw_round_loaf(c, 13, by, 5)
            draw_round_loaf(c, 19, by, 5)
        elif idx == 1:
            # 4 diagonal crusty mini baguettes
            for bx in (7, 11, 16, 20):
                c.rect(bx, by + 1, bx + 3, by + 3, cha[5])
                c.hline(bx, bx + 2, by + 1, cha[7])
                c.px(bx + 1, by + 2, yel[4])
                c.px(bx + 3, by + 3, cha[3])
        else:
            # Golden braided brioche loaves & rolls
            draw_round_loaf(c, 7, by, 6)
            c.rect(14, by + 1, 17, by + 3, org[4])
            c.hline(14, 16, by + 1, yel[4])
            draw_round_loaf(c, 19, by, 5)

    # Bottom structural steel tie-bar (y=41..42)
    c.hline(4, 27, 41, stl[4])
    c.hline(4, 27, 42, stl[1])

    # Front vertical steel posts drawn OVER tray corners so breads sit genuinely inside rack!
    for fx, hi_col, sh_col in ((4, stl[6], stl[3]), (26, stl[4], stl[1])):
        c.vline(fx, 5, 42, sh_col)
        c.vline(fx + 1 if fx == 4 else fx, 5, 42, hi_col)
        if fx == 4:
            c.vline(3, 5, 42, stl[0])
        else:
            c.vline(27, 5, 42, stl[0])

    # 4 heavy-duty swivel caster wheels (2 front at x=4..6, 25..27; 2 rear slightly higher at x=7..8, 23..24)
    # Rear casters (y=42..44)
    for wx in (7, 23):
        c.rect(wx, 42, wx + 1, 43, stl[3])
        c.rect(wx, 43, wx + 1, 44, asp[1])
    # Front casters (y=43..46)
    for wx in (4, 25):
        c.rect(wx, 43, wx + 2, 43, stl[5])
        c.rect(wx, 44, wx + 2, 45, asp[0])
        c.px(wx + 1, 44, asp[3])
        c.px(wx, 46, wod_shadow)

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-bak-knead.png — 48x32 (3x2, Class A)
# 밀가루 반죽 원목 제빵 작업대
# ---------------------------------------------------------------------------
def make_bak_knead() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    strw = R["straw"]
    stl = R["steel"]
    blu = R["blue"]
    red = R["red"]
    mpl = R["maple"]

    # Floor contact shadow
    c.hline(4, 45, 30, dwd[0])
    c.hline(5, 44, 29, wod[0])

    # Lower slatted undershelf between legs (y=24..27, x=6..41)
    c.rect(6, 24, 41, 26, cha[3])
    for sx in range(7, 41, 4):
        c.hline(sx, min(40, sx + 2), 25, flw[3])
    c.hline(6, 41, 27, wod[1])
    # Grain flour sack (x=9..16, y=22..26) & gingham baker towel (x=28..35, y=23..26) on lower shelf
    c.rect(9, 22, 16, 25, strw[3])
    c.hline(10, 15, 22, strw[4])
    c.hline(10, 15, 23, red[3])  # sack stripe
    c.rect(28, 23, 35, 25, crm[5])
    for gx in range(29, 35, 2):
        c.px(gx, 24, red[3])
        c.px(gx, 25, red[4])

    # Four sturdy square oak legs (front legs x=4..7, x=40..43, y=19..29; rear legs peek at x=8..9, 38..39)
    for lx in (4, 40):
        c.rect(lx, 19, lx + 3, 29, cha[4])
        c.vline(lx, 19, 29, wod[0])
        c.vline(lx + 1, 19, 28, cha[6])
        c.vline(lx + 3, 19, 29, wod[1])
        c.hline(lx + 1, lx + 2, 29, wod[0])

    # Front apron with two flour-bin drawers (y=19..23, x=8..39)
    c.rect(8, 19, 39, 23, cha[4])
    c.hline(8, 39, 19, wod[2])
    c.hline(8, 39, 23, wod[1])
    for dx0, dx1 in ((9, 22), (25, 38)):
        c.box_outline(dx0, 20, dx1, 22, wod[2])
        c.hline(dx0 + 1, dx1 - 1, 21, flw[4])
        knob_x = (dx0 + dx1) // 2
        c.px(knob_x, 21, cha[1])
        c.px(knob_x, 20, cha[7])

    # Heavy butcher-block tabletop (3/4 top plane: y=4..16, front thick end-grain slab: y=17..18)
    # Raised wooden backsplash curb along back edge (y=3..4, x=3..44)
    c.hline(3, 44, 3, wod[1])
    c.hline(3, 44, 4, ced[6])
    c.px(2, 4, wod[1])
    c.px(45, 4, wod[1])

    # Laminated butcher-block plank rows (y=5..16, x=2..45)
    for y in range(5, 17):
        c.px(2, y, wod[1])
        c.px(45, y, wod[0])
        strip = (y - 5) % 3
        base = ced[5] if strip == 0 else (flw[4] if strip == 1 else ced[4])
        alt = ced[6] if strip == 0 else (flw[5] if strip == 1 else cha[6])
        for x in range(3, 45):
            # Subtle butcher-block laminated block joints
            joint = ((x + strip * 7) % 11 == 0)
            col = flw[3] if joint else (alt if (x + y) % 5 == 0 else base)
            c.px(x, y, col)
    # Sunlit left bevel of tabletop
    c.vline(3, 5, 16, ced[6])

    # Thick front end-grain edge of butcher block (y=17..18, x=2..45)
    c.hline(2, 45, 17, cha[5])
    for x in range(3, 45):
        c.px(x, 17, cha[6] if (x // 2) % 2 == 0 else flw[3])
        c.px(x, 18, cha[3] if (x // 2) % 2 == 0 else wod[2])
    c.px(2, 17, wod[0])
    c.px(45, 17, wod[0])
    c.px(2, 18, wod[0])
    c.px(45, 18, wod[0])
    c.hline(3, 44, 19, wod[1])

    # --- Props on Butcher-Block Top ---
    # 1) Blue-and-white ceramic flour mixing bowl on top-left (x=5..11, y=6..11)
    c.ellipse(8, 10, 3.2, 2.0, blu[2])
    c.ellipse(8, 9, 3.2, 2.0, blu[4])
    c.ellipse(8, 8, 2.6, 1.5, whi[5])
    c.ellipse(8, 8, 2.0, 1.0, whi[6])  # mounded white flour inside bowl
    c.px(6, 9, blu[5])

    # 2) Organic dusted white flour patch across center work zone (x=13..31, y=8..15)
    c.ellipse(22, 12, 8.2, 3.1, crm[4])
    c.ellipse(21, 11.5, 6.5, 2.3, whi[5])
    c.ellipse(20, 11.5, 4.2, 1.5, whi[6])
    # Scattered flour dust specks around patch
    for fx, fy in ((12, 13), (14, 9), (29, 9), (31, 13), (17, 15), (27, 15), (32, 11)):
        c.px(fx, fy, whi[5])

    # 3) Wooden rolling pin with red-maple handles (x=13..26, y=6..8)
    c.hline(13, 14, 7, mpl[3])  # left handle
    c.px(13, 6, mpl[4])
    c.rect(15, 6, 23, 8, cha[6])  # barrel
    c.hline(15, 23, 6, yel[5])    # flour-dusted sunlit top of barrel
    c.hline(15, 23, 8, cha[3])    # shadow underside
    c.hline(24, 25, 7, mpl[3])    # right handle
    c.px(25, 8, mpl[1])

    # 4) Three plump proofed dough balls (x=15..29, y=10..15)
    for dcx, dcy, rx, ry in ((17, 12, 2.6, 1.9), (23, 13, 2.9, 2.1), (28, 11, 2.2, 1.7)):
        c.ellipse(dcx, dcy + 0.6, rx, ry, cha[4])
        c.ellipse(dcx, dcy, rx, ry, yel[4])
        c.ellipse(dcx - 0.5, dcy - 0.4, rx * 0.65, ry * 0.65, yel[5])
        c.px(int(dcx - 1), int(dcy - 1), whi[6])  # flour dusting on dough crown

    # 5) Steel wire balloon whisk & wooden bench scraper on right (x=33..42, y=7..14)
    # Wooden handle of whisk (x=34..36, y=7..9) -> wire loops (x=36..40, y=9..13)
    c.line(34, 7, 36, 9, cha[5])
    c.px(34, 7, cha[7])
    c.ellipse_ring(38.5, 11.2, 2.4, 1.9, stl[5], inner_ratio=0.55)
    c.px(38, 11, stl[6])
    c.px(40, 12, stl[3])
    # Steel dough bench scraper (x=39..43, y=6..9)
    c.hline(39, 43, 6, cha[5])  # wood grip
    c.rect(39, 7, 43, 8, stl[5])
    c.hline(39, 43, 9, stl[2])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-bak-cafe-t.png — 32x32 (2x2, Class A)
# 시골 카페 야외 화이트 파라솔 원탁
# ---------------------------------------------------------------------------
def make_bak_cafe_t() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    cha = R["cha"]
    dwd = R["darkwood"]
    kur = R["kuro"]
    tel = R["teal"]
    red = R["red"]
    yel = R["yellow"]

    # Ground contact shadow
    c.ellipse(16, 29, 10.5, 2.0, dwd[0])

    # Wrought-iron bistro tripod base & feet under tablecloth (y=26..30)
    c.rect(15, 25, 16, 29, kur[1])
    c.line(15, 27, 9, 29, kur[1])
    c.line(16, 27, 22, 29, kur[1])
    c.px(9, 29, kur[3])
    c.px(22, 29, kur[2])
    c.px(15, 29, kur[2])

    # Draped white linen tablecloth front skirt (y=19..26, x=3..28)
    for x in range(4, 28):
        dx = abs(x - 15.5)
        scallop = 1 if (x % 4 in (1, 2)) else 0
        y_bot = int(26 - (dx * dx) / 38.0) + scallop
        fold = (x % 4)
        col = whi[5] if fold == 0 else (cwh[4] if fold == 1 else (cwh[3] if fold == 2 else cwh[2]))
        if x >= 23:
            col = cwh[2] if fold != 0 else cwh[3]
        for y in range(19, y_bot + 1):
            c.px(x, y, col)
        c.px(x, y_bot, cwh[0])  # crisp linen hem outline
    c.vline(3, 18, 22, cwh[0])
    c.vline(28, 18, 22, cwh[0])

    # Round tabletop (3/4 ellipse: cx=15.5, cy=18.0, rx=12.5, ry=5.2 -> y=13..23)
    c.ellipse(15.5, 18.2, 12.6, 5.3, cwh[1])
    c.ellipse(15.5, 17.8, 12.2, 4.9, whi[5])
    c.ellipse(14.8, 17.3, 10.2, 3.9, whi[6])
    # Subtle parasol shade cast onto back-center of cloth
    c.ellipse(15.5, 15.2, 5.5, 1.8, cwh[3])

    # --- Tea service on white linen tabletop (fully visible in front of pole!) ---
    # 1) Mint-celadon porcelain teapot on left (x=6..12, y=15..20)
    c.ellipse(9, 18, 2.6, 2.0, tel[3])
    c.ellipse(8.7, 17.6, 2.1, 1.5, tel[4])
    c.px(8, 17, tel[5])          # specular glaze
    c.hline(8, 10, 15, tel[4])   # lid
    c.px(9, 14, yel[4])          # brass lid finial
    c.line(6, 17, 5, 16, tel[4]) # spout left
    c.px(12, 17, tel[2])         # handle right
    c.px(12, 18, tel[2])
    # Matching teacup beside teapot (x=12..14, y=19..21)
    c.rect(12, 19, 14, 20, whi[6])
    c.px(13, 19, cha[4])         # tea inside cup
    c.hline(12, 14, 21, tel[3])  # saucer

    # 2) Porcelain dessert plate of golden berry scones on right (x=18..25, y=16..21)
    c.ellipse(21.5, 19.0, 3.8, 2.0, cwh[2])
    c.ellipse(21.5, 18.7, 3.2, 1.6, whi[6])
    # Three golden scones with strawberry jam dots
    for sx, sy in ((20, 18), (23, 18), (21, 19)):
        c.rect(sx, sy, sx + 1, sy + 1, cha[6])
        c.px(sx, sy, yel[4])
        c.px(sx + 1, sy, red[3])

    # Slender honey-oak parasol pole rising from center of table (x=15..16, y=10..17)
    c.vline(15, 10, 17, cha[6])
    c.vline(16, 10, 17, cha[2])
    c.hline(15, 16, 17, yel[3])  # brass table grommet ring

    # High scalloped white-and-cream garden parasol canopy (y=1..10, x=2..29)
    # Compact tilted-high 3/4 dome so tabletop props below y=14 remain 100% clear!
    for y in range(2, 10):
        t = (y - 2) / 7.0
        half_w = int(4 + 9.5 * (t ** 0.62))
        lx, rx = 16 - half_w, 15 + half_w
        for x in range(lx, rx + 1):
            # 8 ribbed canvas panels radiating from apex (15.5, 2)
            rel = (x - 15.5) / max(1.0, half_w)
            panel = int((rel + 1.0) * 3.5)
            if x == lx or x == rx or y == 2:
                col = cwh[0]
            elif rel < -0.35:
                col = whi[6] if panel % 2 == 0 else crm[5]
            elif rel < 0.25:
                col = whi[5] if panel % 2 == 0 else crm[4]
            else:
                col = cwh[3] if panel % 2 == 0 else crm[3]
            # Rib seam lines
            if abs(rel + 0.5) < 0.08 or abs(rel) < 0.06 or abs(rel - 0.5) < 0.08:
                col = crm[3] if rel < 0 else cwh[2]
            c.px(x, y, col)

    # Scalloped parasol valance fringe along y=9..10
    for x in range(3, 29):
        dip = 1 if ((x + 1) % 4 in (0, 1)) else 0
        c.px(x, 9 + dip, whi[5] if x < 18 else cwh[3])
        c.px(x, 10 + dip, cwh[1])

    # Wooden parasol top finial at (15..16, 1)
    c.hline(15, 16, 1, cha[5])
    c.px(15, 1, cha[7])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-bak-espr.png — 48x32 (3x2, Class A)
# 카페 황동 에스프레소 머신 카운터
# ---------------------------------------------------------------------------
def make_bak_espr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    gls = R["glass"]
    tel = R["teal"]
    mpl = R["maple"]
    kur = R["kuro"]
    red = R["red"]

    # Ground contact shadow
    c.hline(4, 45, 30, dwd[0])
    c.hline(5, 44, 29, wod[0])

    # --- Coffee Bar Counter Base ---
    # 3/4 Countertop horizontal plane (y=11..17, x=2..45)
    c.hline(3, 44, 11, wod[1])
    for y in range(12, 18):
        c.px(2, y, wod[0])
        c.px(45, y, dwd[0])
        for x in range(3, 45):
            col = flw[4] if (y + x // 6) % 2 == 0 else ced[4]
            if y == 12:
                col = ced[5]
            c.px(x, y, col)
    # Bullnose front counter edge (y=18..19)
    c.hline(2, 45, 18, cha[6])
    c.px(2, 18, wod[0])
    c.px(45, 18, dwd[0])
    c.hline(2, 45, 19, wod[1])

    # Vertical tongue-and-groove wooden counter front (y=20..28, x=3..44)
    c.vline(3, 20, 28, wod[0])
    c.vline(44, 20, 28, dwd[0])
    for x in range(4, 44):
        slat = x % 4
        for y in range(20, 28):
            if y == 20:
                col = wod[2]
            elif slat == 0:
                col = wod[2]
            elif slat == 1:
                col = cha[5] if x < 28 else cha[4]
            else:
                col = cha[4] if x < 30 else cha[3]
            c.px(x, y, col)
    # Polished brass foot-rail across front (y=26..27) & kick plinth (y=28..29)
    c.hline(5, 42, 26, yel[4])
    c.hline(5, 42, 27, yel[1])
    for bx in (7, 23, 40):
        c.px(bx, 26, yel[5])
        c.px(bx, 27, wod[0])
    c.hline(4, 43, 28, dwd[1])

    # --- 1) Polished Brass 2-Group Espresso Machine (x=6..25, y=2..16) ---
    # Cup-warmer top rail & stacked white espresso cups (y=2..5, x=8..23)
    c.hline(9, 22, 2, yel[3])
    # Tiny white demitasse cups on top warmer
    for cx in (10, 13, 19, 21):
        c.rect(cx, 2, cx + 1, 3, whi[6])
        c.px(cx + 1, 3, crm[3])
    # Brass finial crest in center top
    c.px(16, 1, yel[5])
    c.hline(15, 17, 2, yel[4])

    # Upper brass crown plate (3/4 top face of machine: y=4..6, x=7..24)
    c.rect(7, 4, 24, 6, yel[4])
    c.hline(8, 23, 4, yel[5])
    c.box_outline(7, 4, 24, 6, yel[1])

    # Main polished brass & copper boiler housing (y=6..14, x=7..24)
    for y in range(7, 15):
        for x in range(7, 25):
            if x == 7 or x == 24:
                col = yel[0]
            elif x <= 10:
                col = yel[5] if y < 11 else yel[4]  # bright key-light brass highlight
            elif x <= 18:
                col = cha[7] if y % 3 != 0 else org[4]  # warm burnished brass/copper mid
            else:
                col = yel[2] if x < 22 else yel[1]  # rich shaded brass right side
            c.px(x, y, col)

    # Round pressure gauge dial in upper center (x=15..17, y=7..9)
    c.rect(15, 7, 17, 9, whi[6])
    c.px(16, 8, red[3])  # red pressure needle
    c.px(15, 7, yel[2])

    # Twin group heads (x=10..12 and x=18..20, y=10..12) + portafilter handles sticking forward!
    for gx in (10, 18):
        c.rect(gx, 10, gx + 2, 11, stl[4])
        c.px(gx + 1, 10, stl[6])
        # Black portafilter handle angling down-left
        c.line(gx + 1, 11, gx, 13, kur[1])
        c.px(gx, 13, kur[2])
        # White espresso cup sitting on drip grate below group head
        c.rect(gx, 13, gx + 2, 14, whi[6])
        c.px(gx + 2, 14, crm[3])

    # Chrome steam wand on left (x=5..6, y=9..14) & hot-water knob on right
    c.px(6, 8, kur[1])
    c.line(6, 9, 5, 13, stl[5])
    c.px(25, 8, kur[1])

    # Stainless steel drip tray grate on countertop (x=7..24, y=15..16)
    c.rect(7, 15, 24, 16, stl[4])
    for sx in range(8, 24, 2):
        c.px(sx, 15, stl[2])
    c.hline(7, 24, 16, stl[1])

    # --- 2) Burr Coffee Grinder with Glass Bean Hopper (x=28..33, y=4..15) ---
    # Clear glass bean hopper at top (y=4..8, x=29..32) filled with dark roasted beans
    c.hline(29, 32, 4, kur[2])  # hopper lid
    c.rect(29, 5, 32, 8, gls[5])
    c.rect(30, 6, 31, 8, dwd[2])  # coffee beans inside
    c.px(29, 5, whi[6])           # glass reflection
    # Dark-red / brass grinder body (y=9..15, x=28..33)
    c.rect(28, 9, 33, 14, mpl[3])
    c.vline(28, 9, 14, mpl[1])
    c.vline(29, 9, 14, mpl[4])
    c.vline(33, 9, 14, mpl[0])
    c.rect(29, 12, 31, 14, kur[2])  # grounds chute
    c.hline(28, 33, 15, yel[2])     # brass base ring

    # --- 3) Wooden Serving Tray & Ceramic Mugs on Right (x=35..43, y=11..16) ---
    c.rect(35, 13, 43, 16, dwd[2])
    c.box_outline(35, 13, 43, 16, dwd[1])
    # Teal mug (x=36..38, y=11..14)
    c.rect(36, 11, 38, 14, tel[4])
    c.px(36, 11, tel[5])
    c.px(37, 11, dwd[2])  # coffee inside
    c.px(39, 12, tel[3])  # mug handle
    # Cream & terracotta stacked mugs (x=40..42, y=10..15)
    c.rect(40, 12, 42, 15, org[4])
    c.rect(40, 10, 42, 12, crm[6])
    c.px(41, 10, dwd[2])
    c.px(43, 11, crm[4])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-bak-menu.png — 48x32 (3x2, Class A)
# 카페 벽면 수제 원목 메뉴 칠판
# ---------------------------------------------------------------------------
def make_bak_menu() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    wod = R["wood"]
    dwd = R["darkwood"]
    ced = R["cedar"]
    mid = R["midori"]
    fol = R["foliage"]
    whi = R["white"]
    crm = R["cream"]
    yel = R["yellow"]
    pnk = R["pink"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]

    # Wall drop-shadow beneath projecting bottom chalk ledge
    c.hline(3, 45, 29, dwd[0])
    c.hline(4, 44, 28, wod[0])
    c.vline(45, 4, 28, dwd[0])

    # Brass wall mounting hooks at top (x=10, x=37, y=1..2)
    for hx in (10, 37):
        c.rect(hx, 1, hx + 1, 2, yel[4])
        c.px(hx, 1, yel[5])

    # 3/4 Top horizontal thickness of handcrafted oak frame (y=2..4, x=2..44)
    c.hline(3, 43, 2, wod[1])
    c.hline(2, 44, 3, ced[6])
    c.hline(2, 44, 4, cha[6])
    # Wood grain knots on top plane
    for kx in (8, 19, 31, 40):
        c.px(kx, 3, cha[5])

    # Outer oak frame front face (x=2..44, y=5..24)
    c.rect(2, 5, 44, 24, cha[4])
    c.vline(2, 3, 26, wod[0])
    c.vline(44, 3, 26, dwd[0])
    # Left & top frame highlights + mitered corner seams
    c.vline(3, 5, 23, cha[6])
    c.vline(4, 5, 23, cha[5])
    c.vline(42, 5, 23, cha[3])
    c.vline(43, 5, 23, wod[2])
    c.line(2, 4, 5, 7, wod[2])
    c.line(44, 4, 41, 7, wod[2])

    # Recessed inner bezel around dark-green slate (x=5..41, y=6..23)
    c.hline(5, 41, 6, dwd[1])
    c.vline(5, 6, 23, dwd[1])
    c.vline(41, 6, 23, cha[5])

    # Dark-green matte chalkboard slate (x=6..40, y=7..23)
    for y in range(7, 24):
        for x in range(6, 41):
            # Subtle chalk-dusted dark slate green texture
            dust = ((x * 5 + y * 3) % 13 == 0)
            col = mid[2] if dust else (mid[1] if (x + y < 38) else fol[0])
            if y == 7 or x == 6:
                col = mid[0]  # recessed frame shadow cast onto slate
            c.px(x, y, col)

    # --- Hand-lettered Chalk Menu Artwork ---
    # Top cafe header: steaming coffee cup icon (x=8..11, y=8..11) + "CAFE MENU" chalk banner (x=14..32, y=8..10)
    c.px(9, 8, crm[4])  # steam wisp
    c.rect(8, 9, 10, 10, whi[6])
    c.px(11, 9, crm[5])
    c.hline(8, 10, 11, yel[4])
    # Chalk title script strokes
    for tx in (14, 15, 17, 18, 20, 21, 24, 25, 27, 29, 30, 32):
        c.px(tx, 9, yel[5])
        if tx % 2 == 0:
            c.px(tx, 10, yel[4])
    # Decorative chalk divider line at y=12
    c.hline(8, 38, 12, mid[4])
    c.px(23, 12, yel[5])

    # Left column (x=8..21): Coffee & Milk Tea chalk rows + prices
    for ry, label_len, col_lbl in ((14, 7, whi[6]), (16, 6, crm[5]), (18, 8, whi[5]), (20, 5, pnk[5])):
        for lx in range(8, 8 + label_len):
            if (lx + ry) % 4 != 1:
                c.px(lx, ry, col_lbl)
        # Dotted leader + yellow price digits
        c.px(17, ry, mid[4])
        c.px(19, ry, yel[5])
        c.px(20, ry, yel[4])

    # Center vertical dotted chalk divider
    for dy in range(14, 22, 2):
        c.px(23, dy, mid[4])

    # Right column (x=25..39): "PIE SPECIAL" chalk box with cute berry-pie slice illustration!
    c.box_outline(25, 14, 39, 21, pnk[4])
    # Header text inside box
    for sx in (27, 28, 30, 32, 33, 35, 37):
        c.px(sx, 15, yel[5])
    # Mini chalk pie slice icon (x=27..31, y=17..20)
    c.hline(27, 31, 18, org[5])
    c.hline(28, 30, 19, red[4])
    c.px(27, 17, cha[7])
    c.px(29, 17, whi[6])  # dollop of cream!
    # Price beside pie icon (x=34..37, y=18..19)
    c.rect(34, 18, 35, 19, whi[6])
    c.px(37, 18, yel[5])
    c.px(37, 19, yel[4])

    # Projecting 3/4 bottom wooden chalk tray / ledge (y=24..27, x=2..44)
    c.hline(3, 43, 24, ced[6])  # bright top plane of projecting shelf
    c.hline(3, 43, 25, cha[6])
    c.hline(2, 44, 26, cha[4])  # front lip of shelf
    c.hline(2, 44, 27, wod[1])

    # Props resting on chalk ledge: felt wood eraser (x=9..13), colored chalk sticks, & mini herb jar (x=37..40)
    c.rect(9, 23, 13, 24, cha[5])
    c.hline(9, 13, 24, kur_felt := R["kuro"][2])
    c.hline(17, 19, 24, whi[6])   # white chalk stick
    c.hline(21, 22, 24, yel[5])   # yellow chalk
    c.hline(25, 26, 24, pnk[5])   # pink chalk
    # Tiny terracotta pot with green ivy sprig on right corner of ledge
    c.rect(37, 22, 39, 24, org[3])
    c.hline(36, 39, 21, grn[4])
    c.px(38, 20, grn[5])
    c.px(40, 22, grn[3])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-bak-cake.png — 32x32 (2x2, Class A)
# 2단 딸기 생크림 케이크 유리 스탠드
# ---------------------------------------------------------------------------
def make_bak_cake() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    gls = R["glass"]
    red = R["red"]
    pnk = R["pink"]
    grn = R["green"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Ground/tabletop soft shadow under pedestal foot
    c.ellipse(15.5, 28.5, 8.5, 2.2, dwd[0])

    # Fluted crystal-glass pedestal foot & stem (y=22..28)
    c.ellipse(15.5, 27.2, 6.8, 2.1, gls[2])
    c.ellipse(15.5, 26.8, 6.2, 1.8, gls[5])
    c.ellipse(15.0, 26.5, 4.2, 1.1, whi[6])
    # Stem column with crystal knop (x=14..17, y=22..26)
    c.rect(14, 22, 17, 26, gls[4])
    c.vline(14, 22, 26, gls[6])
    c.vline(17, 22, 26, gls[2])
    c.hline(13, 18, 24, gls[5])
    c.px(14, 24, whi[6])

    # Wide scalloped glass cake platter (3/4 ellipse: cx=15.5, cy=19.8, rx=12.5, ry=4.6)
    c.ellipse(15.5, 20.5, 12.6, 4.6, gls[2])
    c.ellipse(15.5, 19.8, 12.5, 4.4, gls[5])
    c.ellipse(15.2, 19.5, 11.4, 3.8, cwh[5])
    # Scalloped crystal glass beads along front platter rim (y=23..24)
    for rx in range(5, 27, 3):
        c.px(rx, 23 + (1 if 11 <= rx <= 20 else 0), whi[6])

    # Lace paper doily liner on platter
    c.ellipse(15.5, 19.2, 10.2, 3.4, crm[4])

    # --- Tier 1 (Bottom Tier): Wide Strawberry Whipped-Cream Cake (x=6..25, y=13..21) ---
    # Cylindrical front wall (y=15..20)
    for y in range(15, 21):
        for x in range(6, 26):
            dx = (x - 15.5) / 10.0
            if y == 20 and abs(dx) > 0.78:
                continue
            if x == 6 or x == 25:
                col = cwh[1]
            elif dx < -0.35:
                col = whi[6]
            elif dx < 0.3:
                col = whi[5]
            else:
                col = crm[3] if dx < 0.7 else cwh[2]
            c.px(x, y, col)
    # Bottom piped cream shell border + sliced ruby strawberries around tier-1 base!
    for sx in range(7, 25, 2):
        by = 20 if 9 <= sx <= 22 else 19
        c.px(sx, by, whi[6] if sx < 18 else crm[4])
    for bx in (8, 12, 16, 20, 23):
        c.rect(bx, 17, bx + 1, 18, red[3])
        c.px(bx, 17, red[4])
        c.px(bx + 1, 18, red[1])

    # Tier 1 top horizontal frosted plane (3/4 ellipse: cx=15.5, cy=14.8, rx=9.6, ry=3.0)
    c.ellipse(15.5, 14.8, 9.6, 3.0, cwh[2])
    c.ellipse(15.5, 14.6, 9.1, 2.7, whi[6])
    # Small strawberries & piped cream rosettes sitting on tier-1 shoulder ledge
    for lx, ly in ((7, 15), (10, 16), (21, 16), (24, 15)):
        c.px(lx, ly, red[3])
        c.px(lx, ly - 1, whi[6])

    # --- Tier 2 (Upper Tier): Frosted White Crown Tier (x=9..22, y=7..15) ---
    for y in range(9, 15):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.0
            if y == 14 and abs(dx) > 0.78:
                continue
            if x == 9 or x == 22:
                col = cwh[1]
            elif dx < -0.3:
                col = whi[6]
            elif dx < 0.35:
                col = whi[5]
            else:
                col = crm[3]
            c.px(x, y, col)
    # Luscious pink-strawberry glaze drips & piped base pearls on Tier 2
    for px in range(10, 22, 2):
        c.px(px, 14, whi[6] if px < 17 else crm[4])
    for dx, dl in ((11, 2), (14, 3), (17, 2), (20, 3)):
        c.vline(dx, 9, 9 + dl, pnk[4])
        c.px(dx, 9 + dl, red[3])

    # Tier 2 top horizontal plane (cx=15.5, cy=8.6, rx=6.6, ry=2.2)
    c.ellipse(15.5, 8.6, 6.6, 2.2, pnk[3])
    c.ellipse(15.5, 8.4, 6.0, 1.9, whi[6])

    # Crown of plump fresh red strawberries + mint leaves atop Tier 2 (y=4..8)
    berries = [(12, 7), (19, 7), (14, 6), (17, 6), (15, 5)]
    for bx, by in berries:
        c.rect(bx, by, bx + 1, by + 1, red[3])
        c.px(bx, by, red[4])
        c.px(bx + 1, by + 1, red[1])
        c.px(bx, by - 1, grn[4])  # fresh green strawberry leaf calyx
    # Mint garnish leaf pair at center top
    c.px(14, 4, grn[5])
    c.px(17, 4, grn[3])
    # Whipped cream rosettes between berries
    c.px(11, 8, whi[6])
    c.px(15, 8, whi[6])
    c.px(20, 8, crm[5])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-bak-tea.png — 48x48 (3x3, Class A)
# 허브티 틴케이스·찻주전자 진열장
# ---------------------------------------------------------------------------
def make_bak_tea() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    mid = R["midori"]
    tel = R["teal"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    dwd = R["darkwood"]
    crm = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    pnk = R["pink"]
    blu = R["blue"]
    red = R["red"]
    org = R["orange"]
    gls = R["glass"]
    grn = R["green"]
    stl = R["steel"]

    # Ground contact shadow
    c.hline(5, 44, 46, dwd[0])
    c.hline(6, 43, 45, wod[0])

    # --- 3/4 Top Oak Cornice Board & Rooftop Tea Props (y=2..8, x=3..44) ---
    c.hline(5, 42, 3, wod[1])
    c.rect(4, 4, 43, 6, cha[6])
    c.hline(4, 43, 4, cha[7])
    c.hline(3, 44, 7, cha[5])
    c.hline(3, 44, 8, wod[1])
    c.px(3, 6, wod[1])
    c.px(44, 6, dwd[0])

    # Top cornice decorative props: ceramic pitcher with dried lavender/roses (left), two vintage tea caddies (right)
    c.rect(9, 2, 12, 5, crm[5])
    c.px(9, 2, whi[6])
    c.px(9, 1, pnk[4])
    c.px(11, 1, pnk[5])
    c.px(10, 2, grn[4])
    c.px(12, 1, blu[4])
    # Vintage large brass & cobalt tea caddies on top right (x=31..39, y=2..5)
    c.rect(31, 2, 34, 5, yel[4])
    c.hline(31, 34, 2, yel[5])
    c.rect(36, 3, 39, 5, blu[3])
    c.hline(36, 39, 2, yel[4])

    # --- Pastel Sage-Wood Hutch Body (y=9..44, x=4..43) ---
    c.rect(4, 9, 43, 44, mid[5])
    c.vline(4, 9, 44, mid[0])
    c.vline(43, 9, 44, mid[0])
    # Pastel sage side stiles (x=5..6 bright left, x=41..42 shaded right)
    c.rect(5, 9, 6, 43, mid[6])
    c.rect(41, 9, 42, 43, mid[3])

    # Dark warm wood planked hutch interior background (x=7..40, y=9..34)
    for y in range(9, 35):
        for x in range(7, 41):
            plank = (x - 7) % 5 == 0
            col = wod[1] if plank else (wod[2] if y % 9 < 3 else wod[3])
            c.px(x, y, col)

    # Three honey-oak shelf planks at y=17..18, y=26..27, y=34..35
    for sy in (17, 26, 34):
        c.hline(7, 40, sy, cha[6])
        c.hline(7, 40, sy + 1, cha[3])

    # --- Shelf 1 (y=10..16): Colorful Pastel Herbal Tea Tins ---
    tins = [
        (8, 11, 4, pnk[4], pnk[5], pnk[2]),     # Rosehip tin
        (13, 10, 5, tel[4], tel[5], tel[2]),    # Peppermint tall tin
        (19, 11, 4, yel[4], yel[5], yel[2]),    # Chamomile tin
        (24, 11, 5, blu[4], blu[5], blu[2]),    # Earl Grey tin
        (30, 10, 4, red[3], red[4], red[1]),    # Hibiscus tall tin
        (35, 11, 5, mid[5], mid[6], mid[3]),    # Matcha green tin
    ]
    for tx, ty, tw, body_c, hi_c, sh_c in tins:
        c.rect(tx, ty + 1, tx + tw - 1, 16, body_c)
        c.vline(tx, ty + 1, 16, hi_c)
        c.vline(tx + tw - 1, ty + 1, 16, sh_c)
        # Metallic lid (3/4 top highlight)
        c.hline(tx, tx + tw - 1, ty, yel[5] if tx % 2 == 0 else stl[6])
        # Tiny cream paper label on front of tin
        c.rect(tx + 1, ty + 3, tx + tw - 2, ty + 4, crm[6])

    # --- Shelf 2 (y=19..25): Ceramic Teapots & Stacked Teacups ---
    # 1) Cream porcelain teapot (x=9..14, y=20..25)
    c.rect(10, 21, 13, 25, crm[5])
    c.vline(10, 21, 25, whi[6])
    c.hline(10, 13, 20, crm[6])
    c.px(11, 19, yel[4])         # knob
    c.line(9, 22, 8, 21, whi[6]) # spout
    c.px(14, 22, crm[3])         # handle
    c.px(14, 23, crm[3])

    # 2) Cobalt-blue ceramic teapot (x=17..22, y=20..25)
    c.rect(18, 21, 21, 25, blu[4])
    c.vline(18, 21, 25, blu[5])
    c.hline(18, 21, 20, blu[5])
    c.px(19, 19, whi[6])
    c.line(17, 22, 16, 21, blu[5])
    c.px(22, 22, blu[2])
    c.px(22, 23, blu[2])

    # 3) Stacked pastel teacups in center-right (x=25..28, y=21..25)
    c.rect(25, 24, 27, 25, pnk[4])
    c.rect(25, 22, 27, 23, whi[6])
    c.rect(26, 20, 28, 21, tel[4])

    # 4) Terracotta kyusu / herbal teapot on right (x=31..38, y=20..25)
    c.rect(32, 21, 36, 25, org[4])
    c.vline(32, 21, 25, org[5])
    c.vline(36, 21, 25, org[2])
    c.hline(33, 35, 20, org[5])
    c.px(34, 19, cha[7])
    c.line(31, 22, 30, 21, org[5])
    c.hline(37, 38, 22, cha[2])  # side wooden kyusu handle

    # --- Shelf 3 (y=28..33): Glass Apothecary Herb Jars & Wooden Tea Boxes ---
    jars = [
        (8, grn[4], grn[5]),   # Green sencha leaves
        (14, yel[4], yel[5]),  # Golden chamomile blossoms
        (20, red[3], pnk[4]),  # Dried rose/hibiscus petals
    ]
    for jx, herb_c, herb_hi in jars:
        c.hline(jx + 1, jx + 3, 28, cha[5])  # cork stopper
        c.rect(jx, 29, jx + 4, 33, gls[5])
        c.rect(jx + 1, 30, jx + 3, 33, herb_c)
        c.px(jx + 1, 30, herb_hi)
        c.vline(jx, 29, 33, whi[6])  # glass highlight

    # Two wooden tea gift boxes on right of Shelf 3 (x=27..39, y=29..33)
    c.rect(27, 29, 32, 33, cha[5])
    c.box_outline(27, 29, 32, 33, cha[3])
    c.rect(29, 30, 30, 32, crm[5])
    c.rect(34, 30, 39, 33, tel[4])
    c.hline(34, 39, 29, cha[6])
    c.px(36, 31, whi[6])

    # --- Lower Pastel Cupboard & Tea-Leaf Drawers (y=36..43, x=7..40) ---
    # Row of 3 small apothecary spice drawers (y=36..38)
    for dx0, dx1 in ((7, 17), (19, 28), (30, 40)):
        c.rect(dx0, 36, dx1, 38, mid[6])
        c.box_outline(dx0, 36, dx1, 38, mid[2])
        mx = (dx0 + dx1) // 2
        c.rect(mx - 1, 37, mx + 1, 37, crm[6])  # label holder
        c.px(mx, 37, yel[4])
    # Two lower pastel cupboard doors (y=39..43)
    for cx0, cx1, knob_x in ((7, 23, 21), (24, 40, 26)):
        c.rect(cx0, 39, cx1, 43, mid[5])
        c.box_outline(cx0, 39, cx1, 43, mid[2])
        c.rect(cx0 + 2, 40, cx1 - 2, 42, crm[5])
        c.px(knob_x, 41, yel[5])

    # Bracket feet at bottom (y=44..45)
    c.hline(4, 43, 44, mid[2])
    c.rect(5, 44, 8, 45, cha[4])
    c.rect(39, 44, 42, 45, cha[3])
    c.px(4, 45, wod[0])
    c.px(43, 45, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-bak-chair.png — 32x32 (2x2, Class A)
# 카페 등나무 라탄 야외 의자 한 쌍
# ---------------------------------------------------------------------------
def _draw_single_rattan_chair(c: Canvas, x0: int, y0: int, facing_right: bool) -> None:
    """Draw one 13x24 woven honey-rattan bistro tub chair in 3/4 view."""
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    kin = R["kinari"]
    wod = R["wood"]
    dwd = R["darkwood"]

    # Contact shadow under 4 splayed bamboo/rattan legs
    c.ellipse(x0 + 6.0, y0 + 22.5, 5.8, 1.5, dwd[0])

    # Rear legs (y0+16 .. y0+21)
    rl_l = x0 + 2
    rl_r = x0 + 10
    c.vline(rl_l, y0 + 16, y0 + 21, cha[3])
    c.vline(rl_r, y0 + 16, y0 + 21, cha[2])
    # Cross-stretcher bar between legs
    c.hline(x0 + 2, x0 + 10, y0 + 19, cha[3])

    # Front legs (y0+16 .. y0+22)
    fl_l = x0 + 1
    fl_r = x0 + 11
    c.vline(fl_l, y0 + 16, y0 + 22, wod[0])
    c.vline(fl_l + 1, y0 + 16, y0 + 22, cha[6])
    c.vline(fl_r - 1, y0 + 16, y0 + 22, cha[4])
    c.vline(fl_r, y0 + 16, y0 + 22, wod[0])
    c.hline(fl_l + 1, fl_r - 1, y0 + 20, cha[4])  # front rattan stretcher rung

    # Curved tub backrest & armrests (y0 .. y0+13, width 13px: x0 .. x0+12)
    # Slight directional asymmetry so left chair angles slightly right, right chair angles slightly left
    shift = -1 if facing_right else 1
    for dy in range(0, 14):
        y = y0 + dy
        taper = 2 if dy == 0 else (1 if dy <= 2 else 0)
        lx = x0 + taper + (0 if facing_right or dy > 3 else 0)
        rx = x0 + 12 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or dy == 0:
                col = cha[1]
            elif dy == 1:
                # Sunlit rolled rattan top crest rail
                col = cha[7] if (x - x0) < 9 else cha[5]
            else:
                # Woven honey-rattan checkerboard texture
                weave = ((x + y) % 2 == 0)
                rel_x = (x - (x0 + 6 + shift * 0.5))
                if rel_x < -2:
                    col = cha[7] if weave else org[4]
                elif rel_x < 3:
                    col = cha[6] if weave else cha[4]
                else:
                    col = cha[5] if weave else cha[3]
            c.px(x, y, col)

    # Inner shaded hollow of backrest above cushion (y0+4 .. y0+9)
    in_l = x0 + (3 if facing_right else 2)
    in_r = x0 + (10 if facing_right else 9)
    for y in range(y0 + 4, y0 + 10):
        for x in range(in_l, in_r + 1):
            weave = ((x + y) % 2 == 0)
            c.px(x, y, cha[4] if weave else cha[2])
    c.hline(in_l, in_r, y0 + 3, cha[2])

    # Plump soft cream linen seat pad cushion (y0+9 .. y0+14)
    pad_l = x0 + (2 if facing_right else 2)
    pad_r = x0 + (10 if facing_right else 10)
    c.rect(pad_l, y0 + 9, pad_r, y0 + 13, crm[5])
    c.hline(pad_l + 1, pad_r - 1, y0 + 9, crm[6])   # sunlit top edge of cushion
    c.hline(pad_l, pad_r, y0 + 10, crm[6])
    c.vline(pad_l, y0 + 10, y0 + 12, crm[6])
    c.vline(pad_r, y0 + 10, y0 + 13, kin[2])
    c.hline(pad_l, pad_r, y0 + 13, kin[3])          # front cushion piping thickness
    # Cute tuft dimple in center of cream seat pad
    c.px(x0 + 6, y0 + 11, kin[3])
    c.px(x0 + 5, y0 + 11, R["white"][6])

    # Front curved rattan armrests wrapping beside cushion (y0+8 .. y0+14)
    if facing_right:
        # Left armrest thicker/closer to camera
        c.rect(x0, y0 + 7, x0 + 2, y0 + 14, cha[6])
        c.vline(x0, y0 + 7, y0 + 14, cha[1])
        c.vline(x0 + 1, y0 + 7, y0 + 13, yel[4])
        c.vline(x0 + 11, y0 + 8, y0 + 14, cha[4])
        c.vline(x0 + 12, y0 + 8, y0 + 14, cha[1])
    else:
        # Right armrest closer
        c.vline(x0, y0 + 8, y0 + 14, cha[1])
        c.vline(x0 + 1, y0 + 8, y0 + 14, cha[5])
        c.rect(x0 + 10, y0 + 7, x0 + 12, y0 + 14, cha[5])
        c.vline(x0 + 10, y0 + 7, y0 + 13, cha[6])
        c.vline(x0 + 12, y0 + 7, y0 + 14, cha[1])

    # Woven rattan front seat apron (y0+14 .. y0+16, x0+1 .. x0+11)
    for y in range(y0 + 14, y0 + 17):
        for x in range(x0 + 1, x0 + 12):
            if x == x0 + 1 or x == x0 + 11 or y == y0 + 16:
                col = cha[1]
            else:
                col = cha[6] if (x + y) % 2 == 0 else cha[3]
            c.px(x, y, col)


def make_bak_chair() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    # Left chair slightly higher-left & angled inward; right chair 1px lower-right & angled inward
    _draw_single_rattan_chair(c, 2, 5, facing_right=True)
    _draw_single_rattan_chair(c, 17, 6, facing_right=False)
    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-bak-crumb.png — 32x16 (2x1, Class C, decal=true)
# 카페 앞 꽃잎·빵부스러기 새 모이(바닥)
# ---------------------------------------------------------------------------
def make_bak_crumb() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    strw = R["straw"]
    crm = R["cream"]
    whi = R["white"]
    pnk = R["pink"]
    grn = R["green"]
    wod = R["wood"]

    # 1) Torn crusty bread heel / flaky croissant corner on left-center (x=8..12, y=6..9)
    c.rect(8, 7, 11, 8, cha[5])
    c.hline(9, 11, 6, cha[6])
    c.px(9, 7, crm[6])    # soft pale crumb interior
    c.px(10, 7, yel[5])
    c.px(8, 8, cha[3])
    c.hline(9, 12, 9, wod[1])  # grounded contact edge

    # 2) Second smaller golden crust chunk on right-center (x=20..22, y=8..10)
    c.rect(20, 8, 22, 9, org[4])
    c.px(20, 8, cha[7])
    c.px(21, 8, crm[5])
    c.hline(20, 22, 10, cha[2])

    # 3) Sunny yellow & blush-pink spring flower petals scattered across patio
    # Yellow buttercup petals (3x2 / 2x2 clusters)
    for px, py in ((4, 4), (15, 3), (25, 5), (13, 11)):
        c.px(px, py, yel[5])
        c.px(px + 1, py, yel[4])
        c.px(px + 1, py + 1, org[3])
    # Blush-pink cherry/apple blossom petals
    for px, py in ((6, 11), (17, 6), (27, 10), (23, 3)):
        c.px(px, py, pnk[5])
        c.px(px + 1, py, pnk[4])
        c.px(px, py + 1, pnk[2])
    # Tiny white daisy petals
    for px, py in ((11, 3), (19, 12)):
        c.px(px, py, whi[6])
        c.px(px + 1, py, crm[4])

    # 4) Two tiny fallen green herb leaflets
    c.px(14, 8, grn[5])
    c.px(15, 9, grn[3])
    c.px(24, 8, grn[4])

    # 5) Cohesive bird-seed & golden bread crumb clusters (each 2px grounded so zero floating noise)
    crumbs = [
        (3, 8, cha[6]),
        (6, 7, yel[4]),
        (7, 10, strw[4]),
        (11, 11, cha[7]),
        (13, 5, org[5]),
        (16, 10, cha[6]),
        (18, 4, strw[5]),
        (18, 9, yel[5]),
        (22, 6, cha[6]),
        (24, 12, strw[4]),
        (26, 8, cha[7]),
        (28, 7, yel[4]),
    ]
    for cx, cy, hi in crumbs:
        c.px(cx, cy, hi)
        c.px_if_empty(cx + 1, cy, cha[3])

    return c


# ---------------------------------------------------------------------------
# Batch Manifest, Strict Verifier & 4x QA Contact Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-bak-case", 3, 2, "Class A", make_bak_case),
    ("fm-w02-bak-rack", 2, 3, "Class A", make_bak_rack),
    ("fm-w02-bak-knead", 3, 2, "Class A", make_bak_knead),
    ("fm-w02-bak-cafe-t", 2, 2, "Class A", make_bak_cafe_t),
    ("fm-w02-bak-espr", 3, 2, "Class A", make_bak_espr),
    ("fm-w02-bak-menu", 3, 2, "Class A", make_bak_menu),
    ("fm-w02-bak-cake", 2, 2, "Class A", make_bak_cake),
    ("fm-w02-bak-tea", 3, 3, "Class A", make_bak_tea),
    ("fm-w02-bak-chair", 2, 2, "Class A", make_bak_chair),
    ("fm-w02-bak-crumb", 2, 1, "Class C (decal)", make_bak_crumb),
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
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b02 Country Bakery, Cafe & Teahouse (4x QA + 1x | farm-valley.json)",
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

        short_id = item_id.replace("fm-w02-", "")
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
