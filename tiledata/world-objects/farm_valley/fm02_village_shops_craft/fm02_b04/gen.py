#!/usr/bin/env python3
"""1-Pass pixel-art generator for FM02 batch fm02_b04.

World: farm_valley
Wave: fm02_village_shops_craft / Batch: fm02_b04
Title: 마을 선술집·여관·커뮤니티 회관 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             warm top-left key light, crisp warm-tinted outlines, zero pillow shading).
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

    def shadow_box(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared warm oak & tavern prop micro-helpers
# ---------------------------------------------------------------------------
def draw_pewter_tankard(c: Canvas, x: int, y: int, foamy: bool = True, handle_right: bool = True) -> None:
    """Draw a 5x6 pewter tankard with top-left metallic gleam and optional cider foam head."""
    stl = R["steel"]
    whi = R["white"]
    cha = R["cha"]
    dwd = R["darkwood"]

    # Contact shadow on counter
    c.hline(x, x + 4, y + 5, dwd[1])
    # Tankard body (x..x+3, y+1..y+4)
    c.rect(x, y + 1, x + 3, y + 4, stl[1])
    c.vline(x + 1, y + 1, y + 4, stl[5])  # top-left key light vertical sheen
    c.vline(x + 2, y + 1, y + 4, stl[3])
    c.px(x + 1, y + 2, stl[6])
    c.hline(x, x + 3, y + 4, stl[2])      # flared pewter base ring

    # Handle
    hx = x + 4 if handle_right else x - 1
    c.px(hx, y + 2, stl[4])
    c.px(hx, y + 3, stl[2])

    if foamy:
        c.hline(x, x + 3, y, whi[5])
        c.px(x + 1, y, whi[6])
        c.px(x + 2, y - 1, whi[6])
        c.px(x + 1, y - 1, whi[5])
        c.px(x + 2, y + 1, whi[5])  # foam drip over rim
    else:
        c.hline(x, x + 3, y + 1, stl[4])
        c.hline(x + 1, x + 2, y + 1, cha[5])


def draw_cider_bottle(c: Canvas, x: int, y_base: int, tone: str = "amber", tall: bool = True) -> None:
    """Draw a crisp 3x7 or 3x6 glass bottle standing on y_base with cork & parchment label."""
    whi = R["white"]
    crm = R["cream"]
    strw = R["straw"]
    gls = R["glass"]

    if tone == "amber":
        rmp = R["cha"]
        out, shd, mid, lit = rmp[1], rmp[3], rmp[5], rmp[7]
    elif tone == "ruby":
        rmp = R["red"]
        out, shd, mid, lit = rmp[0], rmp[2], rmp[3], rmp[5]
    elif tone == "green":
        rmp = R["green"]
        out, shd, mid, lit = rmp[0], rmp[2], rmp[3], rmp[5]
    else:  # copper/berry
        rmp = R["aka"]
        out, shd, mid, lit = rmp[1], rmp[3], rmp[5], rmp[6]

    bh = 4 if tall else 3
    top_y = y_base - bh
    # Bottle body (3px wide: x..x+2)
    c.rect(x, top_y, x + 2, y_base, out)
    c.vline(x, top_y, y_base - 1, mid)
    c.vline(x + 1, top_y, y_base - 1, shd)
    c.px(x, top_y, lit)
    c.px(x, top_y + 1, whi[6])  # specular glass glint
    # Tiny cream label band
    c.px(x + 1, y_base - 1, crm[5])
    c.px(x, y_base - 1, crm[6])
    # Narrow neck + cork stopper
    c.px(x + 1, top_y - 1, gls[5] if tone == "green" else mid)
    c.px(x + 1, top_y - 2, strw[4])


# ---------------------------------------------------------------------------
# 1. fm-w02-tav-bar.png — 64x32 (4x2, Class A)
# 마을 주점 원목 바 카운터·사과주 탭:
# Friendly rustic oak village tavern bar with wooden cider taps and pewter tankards.
# ---------------------------------------------------------------------------
def make_tav_bar() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    stl = R["steel"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]

    # Ground contact shadow shifted bottom-right
    c.shadow_box(3, 28, 62, 30, dwd[0])

    # Main bar counter silhouette (x=2..60, y=6..29)
    # 1) 3/4 Polished Honey-Oak Countertop Plane (y=6..15, 10px deep!)
    c.rect(2, 6, 60, 16, dwd[1])
    c.rect(3, 7, 59, 14, cha[5])
    # Warm top-left sunlight gradient across the wide oak bar top
    c.hline(3, 59, 7, cha[7])
    c.hline(3, 46, 8, cha[6])
    c.hline(47, 59, 8, cha[5])
    for y in range(9, 14):
        base_c = cha[6] if y <= 10 else cha[5]
        c.hline(3, 59, y, base_c)
    # Subtle horizontal plank join seams & woodgrain streaks on top plane
    for sy in (9, 12):
        c.hline(4, 58, sy, flw[3])
        c.hline(5, 22, sy, cha[4])
    for gx, gy in [(8, 8), (15, 10), (35, 11), (44, 8), (52, 13), (27, 13)]:
        c.hline(gx, gx + 3, gy, cha[6] if gy < 11 else flw[4])
    # Left & right bevel edges of top plane
    c.vline(3, 7, 14, cha[7])
    c.vline(59, 7, 14, cha[4])

    # Rounded bullnose front oak counter lip (y=14..16)
    c.hline(3, 59, 14, cha[7])   # bright top-front brow catching light
    c.hline(3, 59, 15, cha[4])   # curved bullnose face
    c.hline(2, 60, 16, dwd[1])   # deep overhang shadow under counter lip

    # 2) Front Elevation Wainscoted Oak Cabinet (x=3..59, y=17..28)
    c.rect(3, 17, 59, 28, dwd[1])
    c.rect(4, 17, 58, 27, wod[3])
    c.hline(4, 58, 17, dwd[2])   # cast shadow under bullnose overhang

    # 5 sturdy vertical carved stiles/pilasters + 4 recessed honey-oak panels
    stile_xs = [4, 17, 31, 45, 57]
    for sx in stile_xs:
        c.rect(sx, 17, sx + 1, 27, cha[3])
        c.vline(sx, 18, 26, cha[4])
        # Under-counter corbel bracket
        c.px(sx, 17, dwd[2])
        c.px(sx + 1, 18, cha[5])

    panel_spans = [(7, 15), (20, 29), (34, 43), (48, 55)]
    for px0, px1 in panel_spans:
        c.rect(px0, 19, px1, 25, wod[1])      # outer recessed shadow frame
        c.rect(px0 + 1, 20, px1 - 1, 24, cha[4])
        c.hline(px0 + 1, px1 - 1, 20, cha[3])
        c.vline(px0 + 1, 20, 24, cha[3])
        c.hline(px0 + 1, px1 - 1, 24, cha[5]) # bottom catch-light of bevel
        # Vertical beadboard groove inside panel
        mid_x = (px0 + px1) // 2
        c.vline(mid_x, 20, 24, wod[2])

    # Plinth base rail (y=27..28)
    c.hline(3, 59, 27, wod[2])
    c.hline(3, 59, 28, dwd[1])

    # Gleaming brass/iron tavern footrail along lower front (y=26..27)
    c.hline(5, 57, 26, yel[4])
    c.hline(5, 32, 26, yel[5])
    c.hline(5, 57, 27, cha[2])
    for bx in (7, 18, 31, 45, 55):
        c.px(bx, 25, cha[2])
        c.px(bx, 26, yel[5])
        c.px(bx, 28, dwd[0])

    # 3) Hero Storytelling Props on the 3/4 Countertop:
    # (A) Center Wooden 3-Tap Apple Cider Font & Recessed Pewter Drip Grate (x=21..35)
    # Drip tray recessed into oak bar (x=21..35, y=10..13)
    c.rect(21, 10, 35, 13, dwd[2])
    c.rect(22, 11, 34, 12, stl[2])
    for gx in range(23, 34, 2):
        c.px(gx, 11, stl[4])
        c.px(gx, 12, stl[1])

    # Carved oak T-bridge cider tap stand (x=22..34, y=3..10)
    # Twin turned wooden pillars
    for px in (23, 32):
        c.rect(px, 5, px + 1, 10, dwd[1])
        c.vline(px, 5, 9, cha[4])
        c.vline(px + 1, 5, 9, wod[2])
    # Horizontal oak tap beam with 3/4 top surface (y=3..6)
    c.rect(21, 3, 35, 6, dwd[1])
    c.hline(22, 34, 3, cha[7])  # 3/4 top edge of tap beam
    c.hline(22, 34, 4, cha[5])
    c.hline(22, 34, 5, wod[3])

    # 3 Wooden Cider Tap Handles rising above beam (y=0..3) + brass spigots below (y=6..8)
    tap_specs = [
        (24, red[4], red[5]),   # Spiced apple cider badge
        (28, cha[6], yel[5]),   # Honey oak reserve badge
        (32, grn[4], grn[5]),   # Crisp orchard pear badge
    ]
    for tx, badge_c, hi_c in tap_specs:
        # Turned wooden handle finial sticking up (y=0..3)
        c.rect(tx, 0, tx + 1, 3, dwd[1])
        c.px(tx, 0, hi_c)
        c.px(tx, 1, badge_c)
        c.px(tx, 2, cha[5])
        # Brass spigot spout (y=6..8)
        c.px(tx, 6, yel[5])
        c.px(tx + 1, 6, yel[3])
        c.px(tx, 7, yel[4])
        c.px(tx, 8, cha[6])  # golden drop ready to fall

    # (B) Left Counter: Pair of frothy pewter tankards + wooden coaster (x=6..17)
    c.rect(6, 11, 10, 13, wod[2])  # coaster
    draw_pewter_tankard(c, 6, 7, foamy=True, handle_right=False)
    draw_pewter_tankard(c, 13, 8, foamy=True, handle_right=True)

    # (C) Right Counter: Serving tray with golden cider glass, bowl of apples & bar towel (x=39..57)
    # Dark walnut serving tray (x=39..48, y=9..13)
    c.rect(39, 9, 48, 13, dwd[2])
    c.rect(40, 10, 47, 12, wod[3])
    # Glass mug of glowing amber cider on tray (x=41..44, y=6..11)
    c.rect(41, 7, 44, 11, cha[2])
    c.rect(41, 8, 43, 10, cha[6])
    c.px(41, 8, cha[7])
    c.hline(41, 43, 6, whi[6])
    c.hline(41, 44, 7, whi[5])
    c.px(45, 8, whi[4])
    c.px(45, 9, whi[3])

    # Small bowl of orchard apples (x=45..48, y=8..11)
    c.hline(45, 48, 11, flw[2])
    c.px(45, 9, red[4])
    c.px(46, 9, red[5])
    c.px(47, 9, red[3])
    c.px(46, 8, grn[4])

    # Folded cream linen bar towel draped neatly on right end (x=51..56, y=10..15)
    c.rect(51, 10, 56, 14, crm[2])
    c.rect(51, 10, 55, 13, crm[5])
    c.hline(51, 55, 10, crm[6])
    c.hline(51, 55, 12, aka[4])  # rustic red tavern stripe on towel
    c.rect(52, 14, 55, 15, crm[4])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-tav-shelf.png — 64x48 (4x3, Class A)
# 선술집 벽면 과실주·유리잔 선반:
# Tall wooden tavern back-bar displaying amber cider bottles, mugs, and hanging herbs.
# ---------------------------------------------------------------------------
def make_tav_shelf() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    stl = R["steel"]
    gls = R["glass"]
    whi = R["white"]
    crm = R["cream"]
    red = R["red"]
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    strw = R["straw"]

    # Floor contact shadow
    c.shadow_box(3, 44, 62, 46, dwd[0])

    # 1) Upper Crown Cornice with 3/4 Top Roof Plane (x=3..60, y=2..8)
    # Raised central tavern pediment arch (x=23..40, y=1..4)
    c.rect(23, 1, 40, 4, dwd[1])
    c.hline(24, 39, 2, cha[7])
    c.hline(24, 39, 3, cha[5])
    # Main cornice 3/4 top ledge (x=3..60, y=3..8)
    c.rect(3, 3, 60, 8, dwd[1])
    c.hline(4, 59, 4, cha[7])    # sunlit 3/4 top front brow
    c.hline(4, 59, 5, flw[4])    # visible top plane of shelf roof
    c.hline(4, 59, 6, cha[5])    # front cornice molding
    c.hline(4, 59, 7, wod[2])    # lower cornice shadow lip
    # Carved red-apple & golden-leaf tavern medallion on center pediment (x=30..33, y=3..6)
    c.rect(30, 4, 33, 6, red[3])
    c.px(30, 4, red[5])
    c.px(31, 4, red[4])
    c.px(31, 3, grn[4])
    c.px(32, 3, yel[4])

    # 2) Upper Display Hutch Body (x=4..59, y=8..31)
    c.rect(4, 8, 59, 31, dwd[1])
    # Side cabinet pillars (3px wide each, left lit, right shaded)
    c.rect(5, 8, 7, 31, cha[4])
    c.vline(5, 8, 31, cha[6])
    c.rect(56, 8, 58, 31, wod[3])
    c.vline(56, 8, 31, cha[4])

    # Recessed dark timber tongue-and-groove back wall (x=8..55, y=8..30)
    for x in range(8, 56):
        col = dwd[3] if (x % 4 != 0) else dwd[2]
        if x % 4 == 1:
            col = wod[2]
        c.vline(x, 8, 30, col)
    # Shadow under top cornice
    c.hline(8, 55, 8, dwd[1])

    # Two interior vertical divider stiles creating 3 cozy bays:
    # Left Bay (x=8..22), Center Bay (x=25..38), Right Bay (x=41..55)
    for dx in (23, 39):
        c.rect(dx, 8, dx + 1, 30, dwd[1])
        c.vline(dx, 9, 30, cha[4])
        c.vline(dx + 1, 9, 30, wod[2])

    # Horizontal Shelf 1 (y=19..20: 1px 3/4 shelf top surface + 1px front lip)
    for sx0, sx1 in [(8, 22), (25, 38), (41, 55)]:
        c.hline(sx0, sx1, 19, cha[6])
        c.hline(sx0, sx1, 20, wod[2])
        c.hline(sx0, sx1, 21, dwd[1])

    # --- Hanging Drying Herb Bundles under top cornice (y=9..15) ---
    # Hung in Center Bay & Right Bay rafters
    herb_spots = [
        (27, mid[5], mid[3], red[4]),    # Dried rosehip & sage
        (32, fol[5], fol[3], yel[4]),    # Chamomile & hops
        (36, mid[6], grn[3], None),      # Rosemary sprig
        (44, grn[4], fol[2], yel[5]),    # Golden hops bundle
        (51, mid[5], mid[3], red[5]),    # Berry & mint bundle
    ]
    for hx, lit_h, shd_h, fleck in herb_spots:
        c.px(hx, 9, strw[4])             # twine tie on hook
        c.px(hx, 10, strw[5])
        c.vline(hx, 11, 13, shd_h)
        c.vline(hx - 1, 11, 13, lit_h)
        c.px(hx + 1, 12, shd_h)
        c.px(hx - 1, 14, lit_h)
        c.px(hx, 14, shd_h)
        if fleck is not None:
            c.px(hx, 12, fleck)

    # --- Shelf 1 Contents (standing on y=18) ---
    # Left Bay (x=8..22): Glowing row of orchard cider & berry wine bottles
    draw_cider_bottle(c, 9, 18, "amber", tall=True)
    draw_cider_bottle(c, 13, 18, "green", tall=True)
    draw_cider_bottle(c, 17, 18, "ruby", tall=False)
    draw_cider_bottle(c, 20, 18, "amber", tall=True)

    # Center Bay (x=25..38): Small horizontal oak reserve cask on cradle (y=14..18)
    c.rect(27, 14, 36, 18, wod[2])
    c.hline(28, 35, 14, cha[6])   # sunlit top stave of mini-keg
    c.hline(28, 35, 15, cha[5])
    c.hline(28, 35, 16, cha[4])
    c.vline(29, 14, 18, stl[3])   # iron hoops
    c.vline(34, 14, 18, stl[3])
    c.px(29, 14, stl[5])
    c.px(34, 14, stl[5])
    c.px(26, 16, yel[4])          # tiny brass spigot on left head

    # Right Bay (x=41..55): Sparkling crystal cider goblets / glassware row
    for gx in (42, 46, 50, 53):
        c.px(gx, 15, gls[6])
        c.px(gx + 1, 15, gls[4])
        c.px(gx, 16, whi[6])
        c.px(gx + 1, 16, gls[5])
        c.px(gx, 17, gls[4])
        c.hline(gx, gx + 1, 18, gls[6])

    # --- Shelf 2 Contents (standing on lower counter back-ledge at y=30) ---
    # Left Bay (x=8..22): More bottles + fat stoneware jug
    draw_cider_bottle(c, 9, 29, "copper", tall=True)
    draw_cider_bottle(c, 13, 29, "amber", tall=True)
    # Stoneware cider jug (x=17..21, y=24..29)
    c.rect(17, 25, 21, 29, ced[2])
    c.rect(18, 25, 20, 28, ced[5])
    c.hline(17, 20, 25, cha[4])  # brown glazed shoulder
    c.px(19, 24, cha[5])
    c.px(18, 26, ced[6])

    # Center Bay (x=25..38): Trio of sturdy pewter & wooden tavern mugs
    draw_pewter_tankard(c, 26, 25, foamy=False, handle_right=True)
    draw_pewter_tankard(c, 33, 25, foamy=False, handle_right=True)

    # Right Bay (x=41..55): Amber bottles & stacked ceramic cups
    draw_cider_bottle(c, 42, 29, "green", tall=True)
    draw_cider_bottle(c, 46, 29, "ruby", tall=True)
    # Stacked cream stoneware mugs (x=50..54, y=25..29)
    c.rect(50, 27, 53, 29, crm[3])
    c.hline(50, 52, 27, crm[6])
    c.rect(51, 24, 54, 26, crm[4])
    c.hline(51, 53, 24, crm[6])

    # 3) Projecting Lower Base Credenza (x=2..61, y=30..45) — juts forward 2px in 3/4 view!
    # 3/4 Countertop ledge surface (y=30..34)
    c.rect(2, 30, 61, 35, dwd[1])
    c.hline(3, 60, 31, cha[7])
    c.hline(3, 60, 32, cha[6])
    c.hline(3, 60, 33, cha[5])
    c.hline(3, 60, 34, flw[3])   # front bevel edge
    # Small spice/pickled-fruit jar & lemon bowl sitting forward on the credenza ledge
    c.rect(20, 28, 22, 32, aka[4])
    c.px(20, 29, whi[6])
    c.hline(20, 22, 28, crm[5])
    c.rect(39, 30, 42, 32, wod[2])
    c.px(40, 29, yel[5])
    c.px(41, 29, yel[4])

    # Credenza front cupboard doors (x=3..60, y=35..45)
    c.rect(3, 35, 60, 45, dwd[1])
    c.rect(4, 36, 59, 43, wod[3])
    c.hline(4, 59, 35, dwd[2])
    doors = [(6, 17), (19, 30), (33, 44), (46, 57)]
    for idx, (dx0, dx1) in enumerate(doors):
        c.rect(dx0, 37, dx1, 42, wod[1])
        c.rect(dx0 + 1, 38, dx1 - 1, 41, cha[4])
        c.hline(dx0 + 1, dx1 - 1, 41, cha[5])
        # Brass door knob on inner meeting stiles
        kx = dx1 - 2 if idx % 2 == 0 else dx0 + 2
        c.px(kx, 39, yel[5])
        c.px(kx, 40, cha[2])
    # Solid plinth base (y=44..45)
    c.hline(3, 60, 44, wod[2])
    c.hline(3, 60, 45, dwd[1])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-tav-table.png — 48x32 (3x2, Class A)
# 선술집 둥근 참나무 식탁·의자 세트:
# Sturdy round village inn table set with cider pitchers, cheese board, and candle.
# ---------------------------------------------------------------------------
def draw_back_chair(c: Canvas, x0: int, y0: int) -> None:
    """Draw curved oak backrest of a tucked tavern chair behind the round table."""
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    # Curved top rail (width 9px: x0..x0+8, y0..y0+7)
    c.rect(x0, y0 + 1, x0 + 8, y0 + 7, dwd[1])
    c.px(x0, y0 + 1, None)
    c.px(x0 + 8, y0 + 1, None)
    c.hline(x0 + 1, x0 + 7, y0, dwd[1])
    c.hline(x0 + 1, x0 + 7, y0 + 1, cha[6])  # sunlit 3/4 top arch of chair back
    c.hline(x0 + 1, x0 + 7, y0 + 2, cha[4])
    # Vertical spindles with gaps showing dark background
    c.rect(x0 + 2, y0 + 3, x0 + 6, y0 + 6, dwd[2])
    for sx in (x0 + 1, x0 + 3, x0 + 5, x0 + 7):
        c.vline(sx, y0 + 3, y0 + 6, cha[4] if sx <= x0 + 4 else wod[3])


def draw_front_stool_chair(c: Canvas, cx: int, cy: int) -> None:
    """Draw a sturdy 3/4 country oak tavern stool/low-chair tucked at front left/right."""
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]

    # Ground shadow under stool legs
    c.ellipse(cx + 1, cy + 7, 4.8, 2.0, dwd[0])

    # 4 splayed turned oak legs (y = cy+1 .. cy+7)
    for lx, ly_end, lit_c in [
        (cx - 3, cy + 6, cha[4]),
        (cx + 3, cy + 6, wod[2]),
        (cx - 1, cy + 7, cha[5]),
        (cx + 2, cy + 7, wod[3]),
    ]:
        c.vline(lx, cy + 1, ly_end, dwd[1])
        c.vline(lx, cy + 2, ly_end - 1, lit_c)
    # Stretcher rung connecting front legs
    c.hline(cx - 3, cx + 3, cy + 4, wod[2])

    # Thick 3/4 round oak seat (visible top ellipse + 2px front rim)
    c.ellipse(cx, cy + 1, 4.6, 2.8, dwd[1])
    c.ellipse(cx, cy + 0.8, 3.9, 2.1, wod[3])
    c.ellipse(cx, cy - 0.3, 3.8, 2.0, cha[5])
    c.ellipse(cx - 0.6, cy - 0.6, 2.6, 1.3, cha[6])
    c.px(cx - 1, cy - 1, cha[7])


def make_tav_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]

    # 1) Ground shadow under central table pedestal
    c.ellipse(24.5, 26.5, 11.0, 3.5, dwd[0])

    # 2) Two back tavern chairs peeking behind table
    draw_back_chair(c, 9, 1)
    draw_back_chair(c, 30, 1)

    # 3) Heavy central turned oak pedestal & 4 trestle feet under table (y=21..29)
    c.rect(21, 21, 26, 27, dwd[1])
    c.rect(22, 22, 24, 26, cha[4])
    c.vline(25, 22, 26, wod[2])
    # Splayed oak trestle feet
    c.rect(16, 26, 21, 28, dwd[1])
    c.hline(17, 21, 26, cha[5])
    c.hline(17, 20, 27, cha[4])
    c.rect(26, 26, 31, 28, dwd[1])
    c.hline(26, 30, 26, cha[4])
    c.hline(27, 30, 27, wod[3])
    c.rect(22, 27, 25, 29, dwd[1])
    c.hline(22, 24, 27, cha[5])

    # 4) Round 3/4 Oak Tabletop (cx=23.5, cy=13.5, rx=14.2, ry=8.4) + 3px front thickness!
    cx, cy, rx, ry = 23.5, 13.5, 14.2, 8.4
    # Lower 3D apron thickness shifted +2.5px down
    c.ellipse(cx, cy + 2.6, rx + 0.6, ry + 0.5, dwd[1])
    c.ellipse(cx, cy + 1.8, rx - 0.3, ry - 0.2, wod[2])
    c.ellipse(cx - 1.5, cy + 1.6, rx * 0.75, ry * 0.8, cha[3])

    # Sunlit 3/4 circular oak tabletop plane
    c.ellipse(cx, cy, rx + 0.6, ry + 0.5, dwd[1])
    c.ellipse(cx, cy, rx - 0.3, ry - 0.3, cha[5])
    # Warm top-left honey-oak highlight zone
    c.ellipse(cx - 2.2, cy - 1.5, rx * 0.72, ry * 0.68, cha[6])
    c.ellipse(cx - 4.0, cy - 2.6, rx * 0.42, ry * 0.38, cha[7])

    # Horizontal oak plank join lines clipped cleanly to tabletop interior
    for py in (9, 13, 17):
        for px in range(10, 38):
            dx = (px - cx) / (rx - 1.2)
            dy = (py - cy) / (ry - 1.0)
            if dx * dx + dy * dy <= 1.0:
                c.px(px, py, flw[3] if px < 28 else cha[4])
    # Front sunlit rim highlight along lower curve of tabletop
    for px in range(12, 36):
        dx = (px - cx) / (rx - 0.8)
        if abs(dx) < 0.92:
            rim_y = int(round(cy + (ry - 0.8) * ((1.0 - dx * dx) ** 0.5)))
            c.px(px, rim_y, cha[6] if px < 26 else cha[4])

    # 5) Cozy Tavern Feast on Tabletop:
    # (A) Glazed terracotta & cream cider pitcher (x=15..19, y=7..13)
    c.rect(15, 9, 19, 13, dwd[1])
    c.rect(16, 9, 18, 12, aka[5])
    c.px(16, 9, aka[6])
    c.hline(16, 18, 11, crm[5])   # cream belly band
    c.rect(16, 7, 18, 8, aka[4])  # spouted rim
    c.px(16, 7, cha[7])           # amber cider inside spout
    c.px(14, 9, aka[5])           # pitcher handle left
    c.px(14, 10, aka[4])
    c.px(14, 11, aka[3])

    # (B) Two cider mugs on table (left x=11..14, y=12..15; right x=32..35, y=10..13)
    for mx, my in [(11, 12), (32, 10)]:
        c.rect(mx, my + 1, mx + 2, my + 3, dwd[1])
        c.px(mx, my + 1, cha[6])
        c.px(mx + 1, my + 1, cha[5])
        c.px(mx, my + 2, cha[5])
        c.hline(mx, mx + 2, my, whi[6])  # frothy top
        c.px(mx + 3, my + 2, wod[3])     # handle

    # (C) Brass candlestick with glowing flame (x=22..24, y=6..12)
    c.hline(21, 24, 12, yel[3])   # brass saucer base
    c.px(22, 12, yel[5])
    c.vline(22, 9, 11, crm[6])    # tallow candle
    c.vline(23, 9, 11, crm[4])
    c.px(22, 7, yel[5])           # bright candle flame
    c.px(22, 8, ora[4])
    c.px(23, 7, ora[5])

    # (D) Wooden cheese board with golden cheddar wedge & sliced apple (x=24..31, y=14..18)
    c.rect(24, 15, 31, 18, wod[2])
    c.rect(25, 15, 30, 17, flw[4])
    # Golden farmhouse cheese wedge
    c.rect(25, 13, 28, 16, ora[3])
    c.hline(25, 28, 13, yel[5])
    c.hline(25, 27, 14, yel[4])
    c.px(26, 15, ora[2])          # Swiss cheese dimple
    # Crisp red apple half beside cheese
    c.px(29, 14, red[4])
    c.px(30, 14, red[3])
    c.px(29, 15, crm[6])
    c.px(30, 13, grn[4])

    # 6) Two Foreground 3/4 Oak Stools tucked left & right
    draw_front_stool_chair(c, 7, 21)
    draw_front_stool_chair(c, 40, 21)

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-tav-piano.png — 48x32 (3x2, Class A)
# 마을 회관 업라이트 원목 피아노:
# Warm honey-oak upright country parlor piano with sheet music and wooden stool.
# ---------------------------------------------------------------------------
def make_tav_piano() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    red = R["red"]
    grn = R["green"]
    fol = R["foliage"]

    # Contact shadows for piano body & foreground stool
    c.shadow_box(6, 25, 43, 27, dwd[0])
    c.shadow_box(17, 28, 32, 30, dwd[0])

    # 1) Upright Piano Main Case (x=5..42, y=2..26)
    c.rect(5, 2, 42, 26, dwd[1])

    # 3/4 Top Lid Plane (x=6..41, y=3..7, 5px deep visible top surface!)
    c.rect(6, 3, 41, 7, cha[6])
    c.hline(6, 41, 3, cha[7])    # back-top rim catchlight
    c.hline(6, 34, 4, cha[7])
    c.hline(6, 41, 6, cha[5])    # hinged lid seam
    c.hline(5, 42, 7, cha[7])    # overhanging front bullnose brow of top lid
    c.hline(6, 41, 8, dwd[2])    # shadow under top lid molding

    # Charming parlor props atop the piano lid:
    # Left: tiny ceramic vase with wildflower & green leaves (x=9..12, y=0..4)
    c.rect(10, 2, 11, 4, aka[5])
    c.px(9, 1, grn[4])
    c.px(12, 1, fol[4])
    c.px(10, 0, red[4])
    c.px(11, 0, yel[5])
    # Right: pyramidal wooden/brass metronome (x=35..38, y=1..5)
    c.rect(35, 3, 38, 5, dwd[1])
    c.rect(36, 1, 37, 4, cha[4])
    c.px(36, 2, yel[5])          # brass pendulum bob
    c.px(37, 3, yel[4])

    # 2) Upper Front Cabinet & Open Sheet Music Desk (y=9..14)
    c.rect(6, 9, 41, 14, cha[4])
    c.vline(6, 9, 14, cha[6])
    c.vline(41, 9, 14, wod[3])
    # Left & right decorative burgundy sound-cloth panels framed in carved oak
    for px0, px1 in [(8, 16), (31, 39)]:
        c.rect(px0, 9, px1, 13, dwd[2])
        c.rect(px0 + 1, 10, px1 - 1, 12, aka[2])
        # Delicate gold/oak fretwork diamond in center of cloth
        mx = (px0 + px1) // 2
        c.px(mx, 10, cha[5])
        c.px(mx - 1, 11, cha[5])
        c.px(mx + 1, 11, cha[4])
        c.px(mx, 12, cha[4])

    # Brass candle sconces flanking the music rest
    for sx in (17, 30):
        c.px(sx, 11, yel[4])
        c.px(sx, 10, crm[6])
        c.px(sx, 9, yel[5])

    # Centered Open Sheet-Music Book on oak music ledge (x=19..28, y=8..13)
    c.rect(19, 8, 28, 13, dwd[2])
    c.rect(20, 8, 23, 12, crm[6])   # left page
    c.rect(24, 8, 27, 12, crm[5])   # right page
    c.vline(24, 8, 12, crm[3])      # center spine crease
    # Tiny musical staff notes
    for nx, ny in [(21, 9), (22, 9), (21, 11), (25, 9), (26, 10), (25, 11)]:
        c.px(nx, ny, wod[2])

    # 3) Projecting 3/4 Keyboard Bed & Side Cheek Blocks (x=4..43, y=14..19)
    c.rect(4, 14, 43, 19, dwd[1])
    # Left & right curved honey-oak cheek arms
    c.rect(5, 14, 7, 18, cha[6])
    c.px(5, 14, cha[7])
    c.rect(40, 14, 42, 18, cha[4])
    c.px(40, 14, cha[5])

    # Crisp 32px wide Ivory & Ebony Keyboard (x=8..39, y=15..17)
    c.rect(8, 15, 39, 17, crm[6])
    # Front vertical key tips & subtle key gaps
    for kx in range(8, 40):
        c.px(kx, 17, crm[4] if (kx % 2 == 0) else whi[6])
    # Ebony black-key groups (2-3 pattern across octaves) on upper half y=15..16
    for kx in range(9, 39):
        mod = (kx - 9) % 7
        if mod in (0, 1, 3, 4, 5) and (kx % 2 == 1 or mod == 4):
            if mod in (0, 2, 4, 5):
                pass
    for bx in (9, 11, 14, 16, 18, 21, 23, 26, 28, 30, 33, 35, 37):
        c.vline(bx, 15, 16, kur[1])
    # Keybed front oak molding (y=18)
    c.hline(5, 42, 18, cha[4])
    c.hline(5, 25, 18, cha[5])

    # 4) Lower Soundboard Knee-Panel, Toe Legs & Brass Pedals (y=19..26)
    c.rect(6, 19, 41, 25, wod[3])
    c.hline(6, 41, 19, dwd[2])    # shadow under projecting keybed
    # Recessed lower soundboard panels
    c.rect(9, 20, 22, 24, wod[2])
    c.rect(10, 21, 21, 23, cha[3])
    c.rect(25, 20, 38, 24, wod[2])
    c.rect(26, 21, 37, 23, cha[3])
    # Left & right front support columns/toe blocks protruding slightly
    c.rect(5, 19, 7, 26, dwd[1])
    c.vline(6, 19, 25, cha[5])
    c.rect(40, 19, 42, 26, dwd[1])
    c.vline(41, 19, 25, cha[4])
    # Twin brass pedals peeking near base center (visible behind/under bench)
    c.px(22, 25, yel[5])
    c.px(25, 25, yel[5])

    # 5) Foreground 3/4 Wooden Piano Bench / Stool (x=16..31, y=21..29)
    # Bench top (x=16..31, y=21..25)
    c.rect(16, 21, 31, 25, dwd[1])
    c.rect(17, 22, 30, 23, cha[6])   # sunlit 3/4 bench top surface
    c.hline(17, 27, 22, cha[7])      # top-left gleam
    c.hline(17, 30, 24, cha[4])      # front apron edge of bench seat
    # 4 sturdy turned wooden bench legs (y=25..29)
    for lx, lit_c in [(17, cha[5]), (20, cha[3]), (27, wod[2]), (30, cha[4])]:
        y_end = 29 if lx in (17, 30) else 28
        c.rect(lx, 25, lx + 1 if lx in (17, 29) else lx, y_end, dwd[1])
        c.vline(lx, 26, y_end - 1, lit_c)

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-tav-dart.png — 32x32 (2x2, Class A)
# 선술집 벽면 다트판·점수 칠판:
# Classic round pub dartboard beside a small wooden chalk tally board.
# ---------------------------------------------------------------------------
def make_tav_dart() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]

    # Drop shadow under projecting lower pub tray & mounting backboard
    c.shadow_box(3, 27, 30, 30, dwd[0])

    # 1) Chunky 3/4 Oak Pub Wainscot Mounting Cabinet with Visible Top Shelf (x=2..29, y=2..28)
    # 3/4 Top Ledge Plane (y=2..5, 4px visible depth!)
    c.rect(2, 2, 29, 6, dwd[1])
    c.hline(3, 28, 3, cha[7])    # sunlit 3/4 top surface back-to-front
    c.hline(3, 28, 4, cha[6])
    c.hline(3, 28, 5, cha[4])    # front cornice edge
    # Brass mounting brackets / decorative pub studs on cornice
    c.px(4, 5, yel[5])
    c.px(27, 5, yel[4])

    # Main twin-bay oak backboard body (x=2..29, y=6..25)
    c.rect(2, 6, 29, 25, dwd[1])
    c.rect(3, 6, 17, 24, wod[2])     # recessed dark cork/felt dart cabinet bay
    c.rect(19, 6, 28, 24, cha[4])    # oak frame around slate tally board
    c.vline(18, 6, 24, dwd[1])       # center divider stile
    c.vline(3, 6, 24, cha[5])        # left outer frame highlight

    # 2) Left Bay: Classic Round Bristle Pub Dartboard (cx=10.0, cy=15.0, r=6.8)
    cx, cy = 10.0, 15.0
    # Cast shadow of thick 3/4 cork dartboard onto backboard
    c.ellipse(cx + 0.8, cy + 1.0, 6.8, 6.8, dwd[0])
    # Outer brass/oak number wire rim + 3/4 top-left rim bevel
    c.ellipse(cx, cy, 6.7, 6.7, dwd[1])
    c.ellipse(cx - 0.2, cy - 0.2, 6.0, 6.0, cha[5])

    # Radial bristle sectors + concentric red/green double & treble rings
    for y in range(9, 22):
        for x in range(4, 17):
            dx = x - cx
            dy = y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            if dist <= 5.6:
                # 8 radial pie wedges using octant parity
                ax, ay = abs(dx), abs(dy)
                octant = (0 if dx >= 0 else 4) + (0 if dy >= 0 else 2) + (1 if ax > ay else 0)
                even_sector = (octant in (0, 3, 5, 6))
                if dist <= 0.9:
                    col = red[4]                     # Inner bullseye
                elif dist <= 1.8:
                    col = grn[3]                     # Outer green bull ring
                elif 3.0 <= dist <= 3.8:
                    col = red[3] if even_sector else grn[3]  # Treble ring
                elif dist >= 4.7:
                    col = grn[4] if even_sector else red[4]  # Double outer ring
                else:
                    col = crm[5] if even_sector else kur[1]  # Cream & black bristle
                c.px(x, y, col)

    # Top-left bright rim glint on dartboard bezel
    c.px(6, 10, yel[5])
    c.px(7, 9, yel[4])

    # Two feathered pub darts stuck into the board at a 3/4 angle!
    # Dart 1: hitting treble-20 / bullseye area at (10, 14), flight up-left at (7..8, 12..13)
    c.px(10, 15, dwd[0])          # dart shadow on board
    c.px(9, 13, stl[5])           # steel barrel
    c.px(8, 12, red[5])           # crimson feather flight
    c.px(7, 12, red[4])
    c.px(8, 11, red[4])
    # Dart 2: stuck at (12, 16), blue feather flight up-right at (14, 14)
    c.px(12, 17, dwd[0])
    c.px(13, 15, stl[5])
    c.px(14, 14, blu[5])
    c.px(15, 14, blu[4])

    # 3) Right Bay: Oak-Framed Dark Slate Chalk Tally Board (x=19..28, y=7..23)
    c.hline(19, 28, 7, cha[6])    # 3/4 top edge of slate frame
    c.rect(20, 8, 27, 22, kur[1]) # dark charcoal slate surface
    c.vline(20, 8, 22, kur[0])    # recessed inner frame shadow
    c.hline(20, 27, 8, kur[0])
    # Crisp white chalk scoreboard divider & pub tally marks ("HOME | AWAY")
    c.hline(21, 26, 11, crm[4])   # header line
    c.vline(24, 9, 21, crm[3])    # center column divider
    c.px(22, 9, whi[6])           # team initial H
    c.px(26, 9, yel[5])           # team initial G
    # Chalk tally marks left column
    c.vline(21, 13, 15, whi[6])
    c.vline(22, 13, 15, crm[5])
    c.px(21, 14, whi[6])
    c.vline(21, 17, 19, crm[5])
    c.vline(22, 17, 19, whi[6])
    # Chalk tally marks right column
    c.vline(25, 13, 15, whi[6])
    c.vline(26, 13, 15, crm[5])
    c.px(25, 18, whi[6])
    c.px(26, 18, crm[5])

    # 4) Projecting 3/4 Bottom Chalk & Spare-Dart Ledge Shelf (x=1..30, y=24..28)
    c.rect(1, 24, 30, 28, dwd[1])
    c.hline(2, 29, 25, cha[7])    # sunlit 3/4 horizontal tray top surface!
    c.hline(2, 29, 26, cha[5])
    c.hline(2, 29, 27, wod[3])    # front apron thickness of tray
    # Props resting on the 3/4 shelf: spare golden/red dart, white chalk stick & felt eraser
    c.hline(5, 8, 25, yel[4])     # spare brass dart barrel
    c.px(4, 25, red[4])           # dart flight
    c.hline(13, 15, 25, aka[4])   # wooden felt chalk eraser
    c.hline(13, 15, 24, crm[4])
    c.hline(22, 24, 25, whi[6])   # stick of white pub chalk
    c.px(26, 25, whi[5])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-tav-desk.png — 48x32 (3x2, Class A)
# 시골 여관 프론트 데스크·열쇠 걸이:
# Welcoming wooden village inn reception desk with guest ledger, brass bell, and room keys.
# ---------------------------------------------------------------------------
def make_tav_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    mid = R["midori"]
    grn = R["green"]

    # Ground contact shadow
    c.shadow_box(3, 28, 46, 30, dwd[0])

    # 1) Upright Carved Oak Inn Key-Rack & Mail Cubby Stand on Back-Right (x=30..44, y=2..15)
    c.rect(30, 2, 44, 15, dwd[1])
    # 3/4 Corniced wooden top of the key-rack stand (y=2..5)
    c.hline(31, 43, 3, cha[7])
    c.hline(31, 43, 4, cha[5])
    c.hline(30, 44, 5, wod[2])
    # Outer oak frame of stand
    c.vline(31, 6, 14, cha[5])
    c.vline(43, 6, 14, wod[3])
    # Left half of stand (x=32..35): 2 mail cubby pigeonholes with white guest letters
    c.rect(32, 6, 35, 13, dwd[2])
    c.hline(32, 35, 9, cha[4])    # cubby divider shelf
    c.rect(33, 7, 34, 8, crm[6])  # letter in upper cubby
    c.rect(32, 11, 34, 12, crm[5])
    c.px(33, 11, red[4])          # wax seal on letter
    c.vline(36, 6, 13, cha[4])    # vertical divider

    # Right half of stand (x=37..42): Dark velvet/wood hook board with 3 hanging brass room keys!
    c.rect(37, 6, 42, 13, dwd[2])
    for kx, ky in [(38, 7), (40, 7), (42, 7)]:
        c.px(kx, ky, yel[5])          # brass hook & key bow
        c.px(kx, ky + 1, yel[4])      # key stem
        c.px(kx, ky + 2, yel[5])      # key bit teeth
        c.px(kx, ky + 3, aka[5])      # numbered wooden key tag fob
    # Second lower key row
    for kx, ky in [(38, 11), (41, 11)]:
        c.px(kx, ky, yel[5])
        c.px(kx, ky + 1, yel[4])
        c.px(kx, ky + 2, red[4])

    # 2) Main 3/4 Reception Desk Countertop Plane (x=2..45, y=10..18)
    c.rect(2, 10, 45, 19, dwd[1])
    c.rect(3, 11, 44, 17, cha[5])
    # Re-stamp key-rack base sitting cleanly on back-right of counter (x=30..44, y=11..14)
    c.hline(30, 44, 14, dwd[1])
    c.hline(29, 43, 15, cha[4])
    # Warm top-left honey-oak sheen across counter
    c.hline(3, 29, 11, cha[7])
    c.hline(3, 29, 12, cha[6])
    c.vline(3, 11, 17, cha[7])
    # Subtle woodgrain & bullnose front rim (y=17..19)
    c.hline(4, 43, 14, flw[3])
    c.hline(3, 44, 17, cha[7])    # bright bullnose brow
    c.hline(3, 44, 18, cha[4])    # rounded front edge
    c.hline(2, 45, 19, dwd[1])    # overhang shadow line

    # 3) Reception Countertop Storytelling Props:
    # (A) Gleaming Brass Service Call Bell on front-left (x=5..9, y=12..16)
    c.hline(5, 9, 16, dwd[2])     # dark base ring
    c.hline(6, 8, 15, yel[3])
    c.rect(6, 13, 8, 14, yel[4])  # brass dome
    c.px(6, 13, whi[6])           # crisp specular glint
    c.px(7, 13, yel[5])
    c.px(7, 12, yel[5])           # top plunger button

    # (B) Forest-Green Desk Blotter + Open Guest Ledger & Feather Quill (x=12..27)
    c.rect(12, 11, 25, 16, mid[2])
    c.rect(13, 12, 24, 15, mid[3])
    # Open leather-bound Guest Register Ledger (x=13..23, y=11..15)
    c.rect(13, 11, 23, 15, aka[2])
    c.rect(14, 11, 18, 14, crm[6])  # left ruled guest page
    c.rect(19, 11, 22, 14, crm[5])  # right ruled guest page
    c.vline(18, 11, 14, crm[3])     # center binding
    # Handwritten guest signatures + trailing crimson silk bookmark ribbon!
    for lx, ly in [(15, 12), (16, 12), (15, 13), (20, 12), (21, 12), (20, 13)]:
        c.px(lx, ly, wod[2])
    c.vline(18, 15, 17, red[4])     # red ribbon hanging over counter brow!
    c.px(18, 18, red[5])

    # Brass inkwell & white goose-feather quill standing upright at (x=25..28, y=7..14)
    c.rect(25, 13, 26, 14, yel[4])  # brass inkpot
    c.px(25, 13, yel[5])
    c.px(26, 11, cha[5])            # quill nib
    c.px(26, 10, whi[5])
    c.px(27, 9, whi[6])             # arching white feather plume
    c.px(27, 8, whi[6])
    c.px(28, 7, whi[5])
    c.px(26, 9, crm[5])

    # Checked-out brass room key on red fob waiting on right counter (x=31..35, y=15..16)
    c.px(32, 16, red[4])
    c.px(33, 16, red[5])
    c.px(34, 16, yel[5])
    c.px(35, 16, yel[4])

    # 4) Front Elevation Welcoming Country Inn Paneling (x=3..44, y=20..28)
    c.rect(3, 20, 44, 28, dwd[1])
    c.rect(4, 20, 43, 27, wod[3])
    c.hline(4, 43, 20, dwd[2])
    # Corner & divider pilasters
    for sx in (4, 16, 30, 42):
        c.rect(sx, 20, sx + 1, 27, cha[4])
        c.vline(sx, 21, 26, cha[5])

    # 3 recessed warm honey-oak panels; center panel bears a welcoming carved golden heart/acorn emblem
    for idx, (px0, px1) in enumerate([(7, 14), (19, 28), (33, 40)]):
        c.rect(px0, 21, px1, 26, wod[1])
        c.rect(px0 + 1, 22, px1 - 1, 25, cha[4])
        c.hline(px0 + 1, px1 - 1, 25, cha[5])
        if idx == 1:
            # Warm carved golden-oak inn crest in center front panel
            c.hline(22, 25, 23, cha[6])
            c.hline(23, 24, 24, yel[4])
            c.px(23, 22, cha[7])
            c.px(24, 22, cha[6])

    # Solid moulded kick-plinth & corner bracket feet (y=27..28)
    c.hline(3, 44, 27, wod[2])
    c.hline(3, 44, 28, dwd[1])
    c.rect(10, 28, 41, 28, dwd[0])  # slight recessed kick-toe shadow between corner feet
    # Small potted green welcome plant beside left base of desk (x=2..5, y=23..28)
    c.rect(2, 26, 4, 28, aka[4])
    c.px(2, 26, aka[6])
    c.px(2, 24, grn[4])
    c.px(3, 24, grn[5])
    c.px(4, 25, grn[3])
    c.px(3, 25, grn[4])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-tav-book.png — 48x48 (3x3, Class A)
# 마을 회관 공동 도서·농사 백과 책장:
# Cozy oak community bookcase filled with colorful almanacs, seed guides, and novels.
# ---------------------------------------------------------------------------
def draw_book_row(
    c: Canvas,
    x_start: int,
    y_shelf: int,
    specs: list[tuple[int, int, list[RGBA], RGBA | None]],
) -> None:
    """Draw a row of 3/4 books standing on y_shelf.
    Each spec = (width, height, color_ramp, band_col).
    Crucial 3/4 detail: 1-2px cream page-block top plane visible atop every book!
    """
    crm = R["cream"]
    dwd = R["darkwood"]
    cx = x_start
    for bw, bh, rmp, band in specs:
        y_top = y_shelf - bh
        # Dark outline / separator between spines
        c.rect(cx, y_top, cx + bw - 1, y_shelf, dwd[1])
        # Visible 3/4 top page-edges plane (y_top)
        c.hline(cx, cx + bw - 1, y_top, crm[5])
        if bw >= 3:
            c.px(cx, y_top, rmp[min(4, len(rmp) - 1)])
        # Spine front face (y_top+1 .. y_shelf)
        lit_idx = min(4, len(rmp) - 1)
        mid_idx = min(3, len(rmp) - 1)
        shd_idx = min(2, len(rmp) - 1)
        for bx in range(cx, cx + bw):
            col = rmp[lit_idx] if bx == cx else (rmp[mid_idx] if bx < cx + bw - 1 else rmp[shd_idx])
            c.vline(bx, y_top + 1, y_shelf, col)
        # Decorative gold/cream title band on spine
        if band is not None:
            c.hline(cx, cx + max(0, bw - 2), y_top + 2, band)
            if bh >= 7:
                c.hline(cx, cx + max(0, bw - 2), y_shelf - 2, band)
        cx += bw


def make_tav_book() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]
    grn = R["green"]
    fol = R["foliage"]
    blu = R["blue"]
    nav = R["navy"]
    tea = R["teal"]
    strw = R["straw"]

    # Ground contact shadow
    c.shadow_box(4, 44, 45, 46, dwd[0])

    # 1) Main Oak Bookcase Frame & 3/4 Top Surface (x=3..44, y=4..45)
    c.rect(3, 4, 44, 45, dwd[1])

    # 3/4 Top Plane of Bookcase (x=4..43, y=5..9, 5px deep visible horizontal top!)
    c.rect(4, 5, 43, 9, cha[6])
    c.hline(4, 43, 5, cha[7])    # back-top rim light
    c.hline(4, 34, 6, cha[7])
    c.hline(4, 43, 8, flw[4])
    # Projecting crown molding front brow (y=9..11)
    c.hline(3, 44, 9, cha[7])
    c.hline(4, 43, 10, cha[4])
    c.hline(4, 43, 11, wod[2])

    # Sturdy 3px Oak Side Uprights (x=4..6 and x=41..43)
    c.rect(4, 11, 6, 44, cha[5])
    c.vline(4, 11, 44, cha[6])
    c.vline(6, 11, 44, wod[3])
    c.rect(41, 11, 43, 44, cha[4])
    c.vline(41, 11, 44, cha[5])
    c.vline(43, 11, 44, wod[2])

    # Recessed dark oak planked interior back (x=7..40, y=12..38)
    for x in range(7, 41):
        c.vline(x, 12, 38, dwd[3] if (x % 4 != 0) else dwd[2])
    c.hline(7, 40, 12, dwd[1])

    # 3 Horizontal Oak Shelves (each showing 1px 3/4 top ledge + 1px front face)
    for sy in (20, 29, 38):
        c.hline(7, 40, sy, cha[6])
        c.hline(6, 41, sy + 1, cha[4])
        if sy < 38:
            c.hline(7, 40, sy + 2, dwd[1])

    # 2) Shelf 1 (y=12..19): Colorful Farm Almanacs, Seed Guides & Botanical Volumes
    draw_book_row(
        c,
        8,
        19,
        [
            (3, 7, grn, yel[4]),   # Spring Seed Guide
            (2, 6, cha, crm[5]),
            (3, 7, red, yel[5]),   # Berry & Orchard Almanac
            (3, 6, blu, crm[5]),   # Rain & Weather Chronicle
            (2, 7, aka, yel[4]),
            (4, 7, fol, yel[4]),   # Thick Herbalist Tome
            (3, 5, yel, aka[3]),
            (3, 7, nav, yel[5]),
        ],
    )
    # Leaning book + small woven seed-jar on right end of Shelf 1 (x=32..39)
    c.line(32, 19, 34, 14, aka[4])
    c.line(33, 19, 35, 14, aka[5])
    c.px(34, 13, crm[5])
    # Tiny amber honey/seed jar bookend (x=37..39, y=16..19)
    c.rect(37, 16, 39, 19, cha[5])
    c.px(37, 17, cha[7])
    c.hline(37, 39, 16, strw[4])

    # 3) Shelf 2 (y=22..28): Village Novels, Ledger Binders & Wooden Seed-Packet Box
    draw_book_row(
        c,
        8,
        28,
        [
            (3, 6, aka, yel[4]),
            (3, 7, tea, crm[5]),
            (2, 5, cha, None),
            (4, 7, red, yel[5]),
            (3, 6, grn, crm[5]),
            (3, 7, blu, yel[4]),
        ],
    )
    # Open-top wooden Seed-Packet Display Box on right of Shelf 2 (x=28..39, y=24..28)
    c.rect(28, 25, 39, 28, wod[2])
    c.rect(29, 26, 38, 28, ced[4])
    c.hline(29, 38, 25, cha[6])
    # Colorful seed packets peeking out of box (carrot orange, sunflower yellow, sprout green)
    c.rect(30, 23, 32, 25, aka[5])
    c.px(31, 23, grn[4])
    c.rect(33, 23, 35, 25, yel[5])
    c.px(34, 24, cha[3])
    c.rect(36, 23, 38, 25, grn[4])
    c.px(37, 23, crm[6])

    # 4) Shelf 3 (y=31..37): Heavy Reference Encyclopedias & Rolled Farm Maps
    draw_book_row(
        c,
        8,
        37,
        [
            (4, 7, nav, yel[4]),
            (4, 7, aka, yel[5]),
            (3, 6, fol, crm[5]),
            (4, 7, cha, yel[4]),
            (3, 7, red, crm[5]),
            (3, 6, tea, yel[4]),
        ],
    )
    # Two horizontal stacked oversized atlases + rolled parchment map on right (x=30..39)
    c.rect(30, 36, 39, 37, grn[3])
    c.hline(30, 38, 36, crm[5])
    c.rect(31, 34, 38, 35, red[3])
    c.hline(31, 37, 34, crm[6])
    # Rolled map scroll resting atop stack
    c.hline(32, 37, 33, strw[5])
    c.px(34, 33, red[4])  # red ribbon tie

    # 5) Lower Twin Oak Drawers & Bracket Feet (y=40..45)
    c.rect(7, 40, 23, 43, wod[2])
    c.rect(8, 41, 22, 42, cha[4])
    c.hline(14, 16, 41, yel[5])  # brass cup pull left drawer

    c.rect(25, 40, 40, 43, wod[2])
    c.rect(26, 41, 39, 42, cha[4])
    c.hline(31, 33, 41, yel[5])  # brass cup pull right drawer

    c.vline(24, 40, 43, cha[5])  # center stile
    c.hline(4, 43, 44, wod[2])
    # Recessed kick cutout at bottom center so left & right bracket feet stand proud
    c.rect(10, 45, 37, 45, None)
    c.shadow_box(10, 45, 38, 46, dwd[0])

    # 6) Cozy Top-of-Bookcase Props (breaking upper silhouette y=1..8):
    # Left: Terracotta pot with trailing green ivy vine cascading over top-left corner!
    c.rect(8, 3, 12, 7, dwd[1])
    c.rect(9, 4, 11, 6, aka[5])
    c.hline(8, 12, 3, aka[6])
    # Lush ivy leaves & trailing vine down left molding
    for lx, ly, lc in [
        (8, 2, grn[4]), (9, 1, grn[5]), (10, 2, fol[4]), (11, 1, grn[4]), (12, 2, fol[3]),
        (7, 3, grn[5]), (6, 5, grn[4]), (5, 7, grn[5]), (6, 8, fol[3]), (5, 9, grn[4]),
        (5, 11, fol[4]),
    ]:
        c.px(lx, ly, lc)

    # Right-top: Stacked horizontal books + little woven straw harvest basket (x=28..39, y=2..7)
    c.rect(27, 5, 34, 7, dwd[1])
    c.hline(28, 33, 5, blu[4])
    c.hline(28, 33, 6, crm[5])
    c.rect(28, 3, 33, 4, red[4])
    c.hline(28, 32, 3, red[5])
    # Little golden globe / apple paperweight on right (x=36..39, y=3..7)
    c.rect(36, 4, 39, 7, strw[2])
    c.rect(37, 4, 38, 6, strw[4])
    c.px(37, 3, red[4])
    c.px(38, 3, yel[5])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-tav-board.png — 48x32 (3x2, Class A)
# 마을 회관 의뢰·심부름 게시판:
# Framed cork village quest board pinned with handwritten neighbor requests and coupons.
# ---------------------------------------------------------------------------
def make_tav_board() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    ora = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    red = R["red"]
    grn = R["green"]
    blu = R["blue"]
    gls = R["glass"]
    pnk = R["pink"]
    mid = R["midori"]

    # Ground contact shadows under twin 3/4 trestle post feet
    c.shadow_box(3, 28, 10, 30, dwd[0])
    c.shadow_box(39, 28, 46, 30, dwd[0])
    c.hline(10, 39, 29, dwd[0])

    # 1) Twin 3/4 Timber Trestle Base Feet & Vertical Oak Posts
    for fx0, px0 in [(3, 5), (39, 40)]:
        # Projecting 3/4 horizontal timber foot-skid (y=26..29)
        c.rect(fx0, 26, fx0 + 5, 29, dwd[1])
        c.hline(fx0 + 1, fx0 + 4, 26, cha[6])  # sunlit 3/4 top face of foot-skid
        c.hline(fx0 + 1, fx0 + 4, 27, cha[4])
        c.hline(fx0 + 1, fx0 + 4, 28, wod[2])
        # Upright oak post (width 3px)
        c.rect(px0, 6, px0 + 2, 27, dwd[1])
        c.vline(px0, 6, 26, cha[5])
        c.vline(px0 + 1, 6, 26, cha[4])

    # 2) Sloped 3/4 Timber Header Canopy Roof (x=2..45, y=2..7, 6px deep visible roof!)
    c.rect(3, 2, 44, 3, dwd[1])
    c.rect(2, 3, 45, 7, dwd[1])
    c.hline(4, 43, 2, cha[7])    # sunlit ridge peak
    c.hline(3, 44, 3, cha[6])    # upper roof slope
    c.hline(3, 44, 4, flw[4])    # plank shingle seam
    c.hline(3, 44, 5, cha[5])    # lower roof eave plane
    c.hline(3, 44, 6, wod[2])    # front eave fascia trim
    # Small golden brass village-quest emblem plaque centered on header (x=21..26, y=5..7)
    c.rect(21, 5, 26, 7, dwd[1])
    c.rect(22, 5, 25, 6, yel[4])
    c.px(22, 5, yel[5])
    c.px(24, 6, aka[4])          # tiny exclamation / crest mark

    # 3) Oak-Framed Warm Cork Bulletin Board (x=6..41, y=7..25)
    c.rect(6, 7, 41, 25, dwd[1])
    c.frame(7, 7, 40, 24, cha[4])
    c.vline(7, 7, 24, cha[5])
    # Projecting 3/4 lower oak chalk/pin ledge (x=6..41, y=23..25)
    c.hline(7, 40, 23, cha[6])   # sunlit top of pin-rail shelf
    c.hline(7, 40, 24, cha[4])   # front edge

    # Warm honey-cork interior texture (x=8..39, y=8..22)
    for y in range(8, 23):
        for x in range(8, 40):
            if y == 8:
                col = wod[2]     # shadow cast by overhead canopy eave
            else:
                mode = (x * 7 + y * 13) % 7
                col = cha[4] if mode < 4 else (ora[2] if mode < 6 else cha[3])
            c.px(x, y, col)

    # 4) Pinned Handwritten Neighbor Requests, Errand Scrolls & Tear-Off Coupons:
    # (A) Left: Large Cream Parchment Harvest Errand Scroll with Wax Seal & Carrot Sketch (x=9..17, y=9..19)
    c.rect(10, 10, 18, 20, wod[2])    # crisp 1px drop shadow on cork
    c.rect(9, 9, 17, 19, crm[5])
    c.hline(9, 16, 9, crm[6])
    c.vline(9, 9, 18, crm[6])
    c.px(13, 9, red[4])               # ruby pushpin at top center
    # Tiny drawn carrot icon + handwritten ink lines
    c.px(11, 11, grn[4])
    c.px(11, 12, aka[5])
    c.px(12, 13, aka[5])
    c.hline(13, 15, 11, wod[2])
    c.hline(14, 16, 13, wod[2])
    c.hline(10, 15, 15, wod[3])
    c.hline(10, 14, 17, wod[3])
    # Red wax seal in bottom-right corner of scroll
    c.rect(15, 17, 16, 18, red[3])
    c.px(15, 17, red[5])

    # (B) Top-Center: Sunny Yellow Neighbor Note with folded dog-ear corner (x=19..26, y=9..14)
    c.rect(20, 10, 27, 15, wod[2])
    c.rect(19, 9, 26, 14, yel[4])
    c.hline(19, 25, 9, yel[5])
    c.px(22, 9, grn[4])               # emerald pushpin
    c.hline(20, 24, 11, cha[3])
    c.hline(20, 23, 13, cha[3])
    c.px(26, 14, cha[4])              # dog-ear fold reveal
    c.px(25, 14, yel[5])

    # (C) Right: Sky-Blue Shop Coupon Flyer with vertical tear-off tabs! (x=29..38, y=9..17)
    c.rect(30, 10, 39, 17, wod[2])
    c.rect(29, 9, 38, 15, gls[6])
    c.hline(29, 38, 9, whi[6])
    c.px(33, 9, red[5])               # red pushpin
    c.hline(30, 36, 11, blu[3])       # header banner
    c.hline(30, 37, 13, blu[4])
    # 4 vertical tear-off coupon tabs along bottom edge (y=16..17)
    for tx in (29, 32, 35, 37):
        if tx <= 37:
            c.rect(tx, 16, min(38, tx + 1), 17, gls[6])
            c.px(tx, 16, blu[4])

    # (D) Bottom-Center: Rose-Pink Bake-Sale / Lost-Cat Card (x=19..27, y=16..21)
    c.rect(20, 17, 28, 22, wod[2])
    c.rect(19, 16, 27, 21, pnk[5])
    c.px(23, 16, blu[4])              # blue pushpin
    c.hline(20, 25, 18, aka[3])
    c.hline(20, 24, 20, aka[4])

    # (E) Bottom-Right: Sage-Green Seed-Swap Notice (x=30..37, y=19..22)
    c.rect(30, 19, 37, 22, mid[7])
    c.px(33, 19, yel[5])              # brass tack
    c.hline(31, 35, 21, mid[3])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-tav-soup.png — 32x32 (2x2, Class A)
# 여관 주방 대형 스튜 가마솥·국자:
# Simmering cast-iron country stew kettle over brick hearth filled with hearty vegetables.
# ---------------------------------------------------------------------------
def make_tav_soup() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    aka = R["aka"]
    brk = R["brick"]
    ora = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    grn = R["green"]

    # Ground contact shadow around circular brick hearth
    c.ellipse(16.5, 27.0, 13.0, 4.2, dwd[0])

    # 1) Circular Rustic Red-Brick Country Hearth Base (cx=15.5, y=14..29)
    # Front masonry cylinder (x=3..28, y=16..29)
    for y in range(16, 30):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            # Curve bottom front contour of circular brick hearth
            bot_curve = 25.0 + 4.2 * ((max(0.0, 1.0 - dx * dx)) ** 0.5)
            top_curve = 18.0 - 3.5 * ((max(0.0, 1.0 - dx * dx)) ** 0.5)
            if top_curve <= y <= bot_curve:
                is_edge = (abs(dx) >= 0.91) or (y >= bot_curve - 0.9)
                if is_edge:
                    col = brk[0]
                else:
                    # Staggered brick courses & warm mortar lines
                    row = (y - 16) // 3
                    mortar_h = ((y - 16) % 3 == 0)
                    mortar_v = ((x + (row % 2) * 3) % 6 == 0)
                    if mortar_h or mortar_v:
                        col = ced[3] if x < 20 else wod[3]
                    else:
                        col = brk[5] if x < 11 else (brk[4] if x < 21 else brk[2])
                        if (x + row) % 5 == 0 and x < 20:
                            col = aka[4]
                c.px(x, y, col)

    # 3/4 Top Rim of Circular Brick Hearth peeking around cauldron waist (cy=17, rx=12.5, ry=4.5)
    c.ellipse(15.5, 17.0, 12.2, 4.2, brk[1])
    c.ellipse(15.5, 17.0, 11.3, 3.5, brk[5])
    c.ellipse(15.5, 17.2, 9.2, 2.8, dwd[0])  # dark firepit well beneath cauldron

    # Arched Front Fire-Mouth Opening with Crackling Logs & Glowing Embers (x=10..21, y=22..28)
    c.rect(10, 23, 21, 28, dwd[0])
    c.hline(11, 20, 22, brk[1])       # brick arch keystone lintel
    c.px(12, 22, brk[4])
    c.px(15, 22, aka[5])
    c.px(18, 22, brk[3])
    # Charred firewood logs & bright hearth flames inside opening
    c.hline(11, 20, 27, dwd[2])       # crossed hearth logs
    c.hline(12, 19, 26, red[2])       # hot coal bed
    for fx, fy, fc in [
        (13, 26, ora[4]), (15, 26, yel[5]), (17, 26, ora[5]), (18, 26, red[4]),
        (14, 25, yel[5]), (16, 25, yel[5]), (12, 25, ora[4]), (19, 25, red[4]),
        (15, 24, ora[5]), (17, 24, ora[4]), (13, 24, red[4]),
    ]:
        c.px(fx, fy, fc)

    # 2) Heavy Cast-Iron Stew Kettle / Cauldron (cx=15.5, y=5..22)
    # Bulbous cast-iron belly sitting over firepit
    c.ellipse(15.5, 14.8, 10.2, 7.2, kur[0])
    c.ellipse(15.5, 14.6, 9.3, 6.4, kur[2])
    # Top-left metallic iron key-light sheen on belly
    c.ellipse(12.2, 13.2, 4.5, 3.5, kur[3])
    c.ellipse(11.2, 12.5, 2.4, 2.0, stl[4])
    # Warm upward firelight bounce on lower-center cast-iron belly!
    c.hline(12, 19, 20, aka[2])
    c.hline(14, 17, 20, ora[2])
    c.hline(13, 18, 19, kur[1])

    # Forged iron side lug-ears & arched bail handle resting toward back
    c.rect(4, 11, 5, 14, kur[0])
    c.px(4, 12, stl[4])
    c.rect(26, 11, 27, 14, kur[0])
    c.px(26, 12, kur[3])
    # Curved iron bail handle arcing behind back rim (y=3..9)
    for bx, by in [(6, 9), (7, 7), (9, 5), (12, 4), (19, 4), (22, 5), (24, 7), (25, 9)]:
        c.px(bx, by, stl[3] if bx < 16 else kur[2])

    # 3) Wide 3/4 Open Cauldron Rim & Hearty Vegetable Stew Surface (cx=15.5, cy=9.5)
    # Rolled cast-iron lip
    c.ellipse(15.5, 9.5, 9.6, 4.6, kur[0])
    c.ellipse(15.5, 9.5, 8.8, 3.9, stl[4])
    c.ellipse(15.8, 9.7, 8.4, 3.6, kur[2])
    # Rich simmering golden-brown country stew surface
    c.ellipse(15.5, 9.8, 7.8, 3.2, cha[4])
    c.ellipse(15.0, 9.7, 6.8, 2.6, cha[5])
    c.ellipse(14.5, 9.5, 4.5, 1.8, ora[3])

    # Floating hearty stew ingredients (carrot coins, potato cubes, green herbs, beef, bubbles!)
    stew_bits = [
        (11, 9, aka[5]), (12, 9, aka[6]),     # bright carrot slice
        (16, 10, aka[5]), (17, 10, ora[5]),   # carrot slice
        (13, 11, yel[5]), (14, 11, crm[5]),   # tender potato chunk
        (19, 9, yel[4]), (20, 9, crm[5]),     # potato chunk
        (14, 8, grn[4]), (15, 9, grn[5]),     # chopped leek & herbs
        (18, 11, grn[4]), (10, 10, grn[4]),
        (16, 8, red[3]), (12, 10, red[4]),    # savory tomato/beef morsel
        (15, 10, whi[6]), (13, 9, yel[5]),    # simmering broth bubbles
    ]
    for sx, sy, sc in stew_bits:
        c.px(sx, sy, sc)

    # 4) Long Carved Wooden Soup Ladle resting diagonally out of the stew up-right (x=18..28, y=2..10)
    # Partially submerged ladle bowl at (18..21, 9..10)
    c.hline(18, 21, 10, wod[2])
    c.hline(18, 20, 9, cha[6])
    # Diagonal oak handle rising over cauldron rim to (27, 2)
    c.line(20, 9, 27, 2, dwd[1])
    c.line(20, 8, 26, 2, cha[6])
    c.px(27, 2, cha[7])
    c.px(28, 3, wod[3])  # hooked handle end

    # 5) Crisp 1px savory steam wisps rising above kettle (100% opaque binary alpha!)
    for wx, wy, wc in [
        (11, 4, crm[5]), (10, 3, whi[6]), (11, 2, crm[6]),
        (15, 3, whi[6]), (16, 2, crm[5]), (15, 1, whi[6]),
    ]:
        c.px(wx, wy, wc)

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-tav-keg.png — 32x32 (2x2, Class A)
# 선술집 뒤뜰 빈 사과주 오크통 묶음:
# Trio of weathered iron-banded oak cider barrels resting on wooden chocks.
# ---------------------------------------------------------------------------
def draw_34_cider_barrel(c: Canvas, cx: float, y_back: int, y_head: float, r_head: float) -> None:
    """Draw a 3/4 foreshortened horizontal iron-banded oak cider barrel facing forward.
    Shows BOTH the curved sunlit top stave cylinder (y_back .. y_head) AND the circular
    recessed front oak head centered at (cx, y_head) with chime bevel & corked bung hole.
    """
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    strw = R["straw"]
    red = R["red"]

    # 1) Foreshortened 3/4 Top Cylinder Belly (y = y_back .. int(y_head))
    y_mid = (y_back + int(y_head)) // 2
    hoop_ys = {y_back + 1, int(y_head) - 3}
    for y in range(y_back, int(y_head) + 1):
        # Slight bilge swell in the middle of the barrel staves
        t = (y - y_back) / max(1.0, (y_head - y_back))
        bilge = 0.7 * (1.0 - (2.0 * t - 1.0) ** 2)
        rx = r_head + bilge
        # Curved back-end contour at y_back
        if y == y_back:
            rx -= 1.4
        elif y == y_back + 1:
            rx -= 0.5
        x0 = int(round(cx - rx))
        x1 = int(round(cx + rx))
        is_hoop = y in hoop_ys
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(rx, 0.1)
            if x == x0 or x == x1 or y == y_back:
                col = kur[0] if is_hoop else dwd[1]
            elif is_hoop:
                # Weathered dark-iron barrel hoop wrapping across 3/4 top belly
                if nx < -0.35:
                    col = stl[4]
                elif nx < 0.2:
                    col = stl[3]
                elif nx < 0.6:
                    col = kur[2]
                else:
                    col = kur[1]
            else:
                # Longitudinal weathered oak staves with top-left warm key light
                stave_seam = (int(round(x - cx)) % 3 == 0)
                if stave_seam:
                    col = wod[3] if nx < 0.1 else wod[2]
                elif nx < -0.35:
                    col = cha[6] if y < y_mid + 2 else ced[5]
                elif nx < 0.15:
                    col = cha[7] if (y <= y_back + 3 and nx < -0.05) else cha[5]
                elif nx < 0.55:
                    col = cha[4]
                else:
                    col = wod[3]
            c.px(x, y, col)

    # Top-center wooden bung stopper on top stave belly + iron rivet glints
    bx = int(round(cx))
    c.px(bx, y_mid - 1, dwd[2])
    c.px(bx, y_mid, strw[4])
    c.px(int(round(cx - r_head * 0.45)), y_back + 1, stl[5])

    # 2) Circular Front Oak Barrel Head & Chime Rim centered at (cx, y_head)
    # Outer dark outline
    c.ellipse(cx, y_head, r_head + 0.6, r_head + 0.4, dwd[1])
    # Raised outer wooden chime bevel ring
    c.ellipse(cx, y_head, r_head - 0.1, r_head - 0.3, cha[5])
    c.ellipse(cx - 0.4, y_head - 0.4, r_head - 0.5, r_head - 0.6, cha[6])
    # Recessed inner shadow inside chime
    c.ellipse(cx + 0.2, y_head + 0.2, r_head - 1.2, r_head - 1.3, wod[2])
    # Flat recessed oak head planks
    c.ellipse(cx + 0.3, y_head + 0.3, r_head - 1.5, r_head - 1.6, flw[3])

    # Vertical plank seams & weathered orchard-apple stamp + lower tap bung hole on front head
    ix_min = int(round(cx - r_head + 2))
    ix_max = int(round(cx + r_head - 2))
    iy_min = int(round(y_head - r_head + 2))
    iy_max = int(round(y_head + r_head - 2))
    for y in range(iy_min, iy_max + 1):
        for x in range(ix_min, ix_max + 1):
            dx = (x - cx) / max(r_head - 1.6, 0.5)
            dy = (y - y_head) / max(r_head - 1.7, 0.5)
            if dx * dx + dy * dy <= 1.0:
                if int(round(x - cx)) in (-2, 2):
                    c.px(x, y, wod[2])
                elif dx + dy < -0.2:
                    c.px(x, y, cha[5])

    # Faded red cider-orchard stencil mark & dark empty tap-spigot hole near bottom of head
    hx, hy = int(round(cx)), int(round(y_head))
    c.px(hx, hy - 1, red[3])
    c.px(hx - 1, hy - 1, red[4])
    c.px(hx, hy + 2, dwd[0])      # open empty tap hole
    c.px(hx + 1, hy + 2, strw[3]) # wooden spigot plug lip


def make_tav_keg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    mos = R["moss"]
    strw = R["straw"]

    # Ground contact shadow beneath wooden chock beams
    c.shadow_box(3, 27, 30, 30, dwd[0])

    # 1) Heavy Notched Wooden Chock Skid Beams & Triangular Wedge Blocks (x=2..29, y=23..29)
    # Back timber chock rail (y=23..25) & front timber chock rail (y=26..29)
    c.rect(2, 24, 29, 29, dwd[1])
    c.hline(3, 28, 25, cha[5])    # sunlit 3/4 top face of front timber chock beam
    c.hline(3, 28, 26, cha[4])
    c.hline(3, 28, 27, wod[3])    # front vertical face of beam
    c.hline(3, 28, 28, wod[2])

    # Angled wooden wedge chocks cradling left & right barrels on top of beam
    for wx0, wx1 in [(2, 5), (13, 18), (26, 29)]:
        c.rect(wx0, 23, wx1, 26, dwd[1])
        c.hline(wx0 + 1, wx1 - 1, 23, cha[6])
        c.hline(wx0 + 1, wx1 - 1, 24, cha[4])

    # Subtle backyard moss flecks on weathered lower chock corners
    c.px(4, 27, mos[3])
    c.px(5, 28, mos[2])
    c.px(27, 27, mos[3])

    # 2) Bottom Pair of Weathered Iron-Banded Oak Cider Barrels resting in the chocks
    # Bottom-Left Barrel (cx=8.5, y_back=12, y_head=21.0, r=5.4)
    draw_34_cider_barrel(c, 8.5, 12, 21.0, 5.4)
    # Bottom-Right Barrel (cx=22.5, y_back=12, y_head=21.0, r=5.4)
    draw_34_cider_barrel(c, 22.5, 12, 21.0, 5.4)

    # Re-stamp front tip of outer wooden chock wedges overlapping lower barrel edges slightly!
    for wx, lit_c in [(3, cha[6]), (4, cha[5]), (15, cha[5]), (16, wod[3]), (27, cha[5]), (28, wod[3])]:
        c.px(wx, 25, lit_c)
        c.px(wx, 26, wod[3])

    # Cast shadow of top barrel onto shoulders of bottom two barrels
    c.ellipse(15.5, 16.0, 6.4, 3.0, dwd[0])

    # 3) Third Barrel Nestled Atop the Saddle (cx=15.5, y_back=3, y_head=12.0, r=5.4)
    draw_34_cider_barrel(c, 15.5, 3, 12.0, 5.4)

    # 4) Hemp Rope Lashing binding the trio bundle snugly across the saddle!
    # Rope loops over top barrel waist (y=6) and down around outer barrels
    for rx in range(11, 21):
        c.px(rx, 6, strw[5] if rx < 17 else strw[3])
        c.px(rx, 7, strw[3] if rx < 17 else strw[1])
    c.line(10, 8, 5, 15, strw[4])
    c.line(21, 8, 26, 15, strw[3])
    # Rope knot & trailing hemp tail at (18, 7..9)
    c.rect(17, 7, 18, 8, strw[5])
    c.px(18, 9, strw[4])

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Verification & 5x2 4x+1x Preview Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-tav-bar", 4, 2, "Class A", make_tav_bar),
    ("fm-w02-tav-shelf", 4, 3, "Class A", make_tav_shelf),
    ("fm-w02-tav-table", 3, 2, "Class A", make_tav_table),
    ("fm-w02-tav-piano", 3, 2, "Class A", make_tav_piano),
    ("fm-w02-tav-dart", 2, 2, "Class A", make_tav_dart),
    ("fm-w02-tav-desk", 3, 2, "Class A", make_tav_desk),
    ("fm-w02-tav-book", 3, 3, "Class A", make_tav_book),
    ("fm-w02-tav-board", 3, 2, "Class A", make_tav_board),
    ("fm-w02-tav-soup", 2, 2, "Class A", make_tav_soup),
    ("fm-w02-tav-keg", 2, 2, "Class A", make_tav_keg),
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
        "FM02 Farm Valley Village Shops & Craft - Batch fm02_b04 Tavern, Inn & Community Hall (4x QA + 1x | farm-valley.json)",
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
