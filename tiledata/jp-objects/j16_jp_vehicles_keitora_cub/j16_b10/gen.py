#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J16 Japanese Vehicles, Keitora & Super Cub — Batch j16_b10
(차량·바이크·도로 마이크로소품 10종 — all 32x16 px / 2x1 tiles, Class C)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self._px[x, y][3] == 0:
            self.set(x, y, c)

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def shadow_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque rounded rectangular contact shadow on empty pixels."""
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                if (x in (x1, x2)) and (y in (y1, y2)):
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque stepped ground contact shadow on empty pixels."""
        x_min = int(cx - rx - 2)
        x_max = int(cx + rx + 2)
        y_min = int(cy - ry - 2)
        y_max = int(cy + ry + 2)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                d2 = dx * dx + dy * dy
                if d2 <= 0.80:
                    self.set_if_empty(x, y, inner_col)
                elif d2 <= 1.04:
                    if outer_col is not None:
                        if (x + y) % 2 == 0 or d2 <= 0.92:
                            self.set_if_empty(x, y, outer_col)
                    elif (x + y) % 2 == 0:
                        self.set_if_empty(x, y, inner_col)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# 1. jp-j16-wakaba-shoshin (32x16, 2x1, Class C)
# Iconic Japanese green-and-yellow beginner driver wakaba magnet mark beside a
# four-leaf senior driver mark and key fob.
# ==============================================================================
def gen_wakaba_shoshin() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    fl = P["foliage"]
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(5.8, 13.4, 4.6, 1.5, pv[0], pv[1])
    c.shadow_oval(16.8, 13.4, 4.6, 1.5, pv[0], pv[1])
    c.shadow_rect(23, 11, 30, 14, pv[0], pv[1])

    # --- LEFT: Iconic Japanese Wakaba / Shoshinsha Magnet Mark (x=1..10, y=2..13) ---
    # Authentic downward-pointing chevron shield (left half bright yellow, right half emerald green)
    # Top V-notch outline & outer dark magnet contour
    c.hline(2, 3, 2, kr[2])
    c.hline(8, 9, 2, kr[2])
    c.set(4, 3, kr[2])
    c.set(7, 3, kr[2])
    c.hline(5, 6, 4, kr[2])

    # Left & right vertical shield edges (y=3..8)
    c.vline(1, 3, 8, kr[2])
    c.vline(10, 3, 8, kr[1])

    # White vinyl magnet border inside chevron + split Yellow / Green leaf halves
    # Row y=3
    c.set(2, 3, wh[6])
    c.set(3, 3, yl[5])
    c.set(8, 3, gr[4])
    c.set(9, 3, cw[5])
    # Row y=4
    c.set(2, 4, wh[6])
    c.hline(3, 4, 4, yl[5])
    c.hline(7, 8, 4, fl[5])
    c.set(9, 4, cw[4])
    # Rows y=5..8 (full chevron body split cleanly at x=5 | x=6)
    for ry in range(5, 9):
        c.set(2, ry, wh[6] if ry < 8 else cw[4])
        c.hline(3, 5, ry, yl[5] if ry <= 6 else yl[4])
        c.hline(6, 8, ry, gr[4] if ry <= 6 else gr[3])
        c.set(9, ry, cw[4] if ry < 7 else cw[3])
    c.set(3, 5, wh[6])  # crisp top-left glossy vinyl specular glint
    c.set(6, 5, fl[5])

    # Tapered chevron bottom V-point (y=9..12) + 1px dark magnetic rubber backing thickness
    # y=9
    c.set(2, 9, kr[1])
    c.set(3, 9, wh[5])
    c.hline(4, 5, 9, yl[4])
    c.hline(6, 7, 9, gr[3])
    c.set(8, 9, cw[3])
    c.set(9, 9, kr[1])
    # y=10
    c.set(3, 10, kr[1])
    c.set(4, 10, wh[5])
    c.set(5, 10, yl[3])
    c.set(6, 10, gr[2])
    c.set(7, 10, cw[3])
    c.set(8, 10, kr[0])
    # y=11
    c.set(4, 11, kr[1])
    c.set(5, 11, cw[4])
    c.set(6, 11, cw[3])
    c.set(7, 11, kr[0])
    # y=12 (chevron tip + magnetic rubber thickness)
    c.hline(5, 6, 12, kr[0])

    # --- CENTER: Japanese Four-Leaf Clover Koreisha Senior Driver Mark (x=12..21, y=3..13) ---
    # Four-quadrant clover magnet on white die-cut backing:
    # Top-left leaf = Yellow, Top-right leaf = Orange, Bottom-left = Lime, Bottom-right = Deep Green
    c.hline(14, 15, 3, kr[2])
    c.hline(18, 19, 3, kr[2])
    c.hline(13, 20, 4, wh[6])
    c.set(12, 5, kr[2])
    c.set(21, 5, kr[1])
    c.vline(12, 5, 10, kr[2])
    c.vline(21, 5, 10, kr[1])
    c.set(16, 4, kr[2])  # clover top cleft
    c.set(17, 4, kr[2])

    # White vinyl magnet surround
    c.fill_rect(13, 5, 20, 10, wh[5])
    c.hline(13, 15, 4, wh[6])
    c.hline(18, 20, 4, cw[5])
    c.hline(14, 19, 11, cw[3])
    c.hline(14, 19, 12, kr[0])  # 1px 3/4 magnet sheet front edge
    c.set(13, 11, kr[1])
    c.set(20, 11, kr[0])

    # Top-left petal (bright yellow, x=14..16, y=5..7)
    c.fill_rect(14, 5, 16, 7, yl[5])
    c.set(14, 5, wh[6])
    c.set(16, 7, yl[4])
    # Top-right petal (warm orange, x=17..19, y=5..7)
    c.fill_rect(17, 5, 19, 7, or_[4])
    c.set(18, 5, or_[5])
    c.set(19, 7, or_[3])
    # Bottom-left petal (fresh lime green, x=14..16, y=8..10)
    c.fill_rect(14, 8, 16, 10, fl[5])
    c.set(14, 8, fl[6])
    c.set(15, 10, fl[4])
    # Bottom-right petal (deep emerald green, x=17..19, y=8..10)
    c.fill_rect(17, 8, 19, 10, gr[3])
    c.set(17, 8, gr[4])
    c.set(19, 10, gr[2])
    # Tiny crisp white center cross vein highlight
    c.set(16, 8, wh[6])
    c.set(17, 7, cw[5])

    # --- RIGHT: Japanese Smart Car Key Fob & Grooved Metal Key Blade (x=23..30, y=2..13) ---
    # Polished steel split keyring & mechanical spare key blade jutting out top-right (x=26..30, y=2..6)
    c.hline(28, 29, 2, st[5])
    c.set(28, 2, wh[6])
    c.set(30, 3, st[4])
    c.set(27, 3, st[4])
    c.set(29, 4, st[3])  # notched key teeth
    c.set(28, 4, st[5])
    c.set(26, 5, yl[5])  # brass keyring loop linking fob
    c.set(27, 5, yl[4])

    # Sleek Charcoal Smart Key Fob Body (x=23..29, y=6..12)
    c.hline(24, 28, 6, kr[1])
    c.vline(23, 7, 11, kr[1])
    c.vline(29, 7, 11, kr[0])
    c.hline(24, 28, 12, kr[0])

    # 3/4 Top casing face with silver chrome side trim & lock/unlock buttons
    c.fill_rect(24, 7, 28, 10, kr[3])
    c.vline(24, 7, 10, st[5])          # brushed chrome left bezel strip
    c.set(24, 7, wh[6])
    c.hline(25, 28, 7, kr[4])          # sunlit top edge
    c.set(26, 8, wh[6])                # tiny silver automaker emblem
    c.set(26, 9, rd[4])                # red lock/panic micro-button
    c.set(27, 9, kr[5])                # secondary unlock button
    c.hline(24, 28, 11, kr[2])         # 1px front fob thickness bevel

    c.save("jp-j16-wakaba-shoshin")


# ==============================================================================
# 2. jp-j16-helmet-gloves-m (32x16, 2x1, Class C)
# Glossy white Japanese retro open-face moped helmet with goggles resting beside
# brown leather riding gloves.
# ==============================================================================
def gen_helmet_gloves_m() -> None:
    c = Canvas(32, 16)
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["tile"]
    gl = P["glass"]
    rd = P["red"]
    nv = P["navy"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(8.5, 13.5, 7.2, 1.6, pv[0], pv[1])
    c.shadow_oval(24.0, 13.4, 6.2, 1.6, pv[0], pv[1])

    # --- LEFT: Glossy White Retro Japanese Open-Face Moped Helmet + Aviator Goggles (x=1..15, y=2..13) ---
    # Rounded 3/4 dome silhouette
    c.hline(5, 11, 2, cw[1])
    c.hline(3, 13, 3, cw[1])
    c.hline(4, 12, 3, wh[6])
    c.set(3, 3, cw[1])
    c.set(13, 3, cw[0])

    c.fill_rect(2, 4, 14, 10, wh[5])
    c.vline(1, 5, 10, cw[1])
    c.vline(15, 5, 10, tl[1])
    c.set(2, 4, cw[1])
    c.set(14, 4, cw[0])

    # High-gloss pearl-white crown highlights + classic crimson center racing stripe!
    c.fill_rect(3, 4, 11, 5, wh[6])
    c.vline(8, 3, 5, rd[4])            # retro Japanese moped red stripe over crown
    c.vline(9, 3, 5, rd[3])
    c.set(4, 4, wh[6])
    c.set(5, 3, wh[6])
    c.vline(13, 5, 10, cw[3])          # smooth 3/4 right-side spherical shading
    c.vline(14, 5, 10, cw[2])

    # Vintage Aviator Riding Goggles strapped across helmet brow (y=6..8)
    # Brown leather goggle strap wrapping around left & right shell sides
    c.hline(2, 3, 7, wd[3])
    c.hline(13, 14, 7, dw[3])
    # Twin chrome-rimmed goggle lenses (left lens x=4..7, bridge x=8, right lens x=9..12)
    c.stroke_rect(4, 6, 7, 8, st[3])
    c.stroke_rect(9, 6, 12, 8, st[2])
    c.set(8, 7, st[5])                 # chrome nose bridge
    # Sky-blue tinted glass lenses with crisp diagonal white glints!
    c.hline(5, 6, 7, gl[5])
    c.set(5, 6, wh[6])
    c.set(4, 6, st[5])
    c.hline(10, 11, 7, gl[4])
    c.set(10, 6, gl[6])
    c.set(9, 6, st[5])

    # Open-face front cutout rim, dark padded leather neck/ear trim & chin-strap D-ring (y=9..13)
    c.hline(3, 13, 9, wh[5])
    c.hline(4, 12, 10, kr[2])          # dark padded rubber brow/opening trim
    c.fill_rect(4, 11, 12, 12, dw[2])  # warm dark-brown leather interior liner & ear flaps
    c.hline(5, 11, 11, kr[1])          # recessed dark helmet opening shadow
    c.hline(2, 4, 11, dw[3])           # left leather ear-flap skirt
    c.hline(12, 14, 11, dw[1])         # right leather ear-flap skirt
    c.hline(3, 13, 12, dw[1])
    c.hline(4, 12, 13, kr[0])
    c.set(4, 12, st[5])                # gleaming silver chin-strap snap buckle!
    c.set(5, 13, rd[4])                # tiny red quick-release pull tab

    # --- RIGHT: Pair of Chestnut-Brown Leather Riding Gloves (x=17..30, y=4..13) ---
    # 1) Left Leather Riding Glove (x=17..23, y=4..12)
    # Wrist cuff at top-left (y=4..6) with brass snap button
    c.hline(18, 21, 4, dw[2])
    c.fill_rect(18, 5, 21, 6, wd[3])
    c.vline(17, 5, 10, dw[2])
    c.vline(22, 5, 8, dw[1])
    c.set(19, 5, cd[5])
    c.set(20, 5, yl[5])                # brass wrist-strap snap button!
    c.hline(18, 21, 6, dw[2])          # gathered elastic wrist seam

    # Sunlit chestnut palm/back & distinct fingers + thumb on right (y=7..12)
    c.fill_rect(18, 7, 21, 10, wd[5])
    c.hline(18, 21, 7, cd[5])          # padded knuckle ridge highlight
    # Thumb jutting slightly at x=22..23, y=7..9
    c.set(22, 7, wd[4])
    c.set(23, 8, dw[1])
    c.set(22, 8, wd[4])
    c.set(22, 9, dw[1])
    # Separated finger tips at y=10..12
    c.set(18, 11, wd[4])
    c.set(19, 11, dw[2])               # finger cleft shadow
    c.set(20, 11, wd[4])
    c.set(21, 11, wd[3])
    c.hline(18, 21, 12, dw[0])

    # 2) Right Leather Riding Glove slightly offset down-right (x=24..30, y=5..13)
    c.hline(25, 28, 5, dw[2])
    c.fill_rect(25, 6, 28, 7, wd[3])
    c.vline(24, 6, 11, dw[2])
    c.vline(29, 6, 11, dw[1])
    c.set(27, 6, yl[5])                # brass snap button
    c.hline(25, 28, 7, dw[2])          # wrist gather

    # Thumb on left side (x=23..24, y=8..10) + gloved hand & fingers (y=8..13)
    c.set(23, 9, wd[4])
    c.set(23, 10, dw[1])
    c.fill_rect(25, 8, 28, 11, wd[4])
    c.hline(25, 28, 8, cd[5])          # sunlit knuckle protection ridge
    c.set(25, 12, wd[4])
    c.set(26, 12, dw[2])               # finger cleft
    c.set(27, 12, wd[3])
    c.set(28, 12, wd[3])
    c.hline(25, 28, 13, dw[0])

    c.save("jp-j16-helmet-gloves-m")


# ==============================================================================
# 3. jp-j16-plate-kei-white (32x16, 2x1, Class C)
# Pair of authentic Japanese vehicle license plates, one bright yellow kei-car
# plate and one white passenger plate.
# ==============================================================================
def gen_plate_kei_white() -> None:
    c = Canvas(32, 16)
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    fl = P["foliage"]
    st = P["steel"]
    kr = P["kuro"]
    tl = P["tile"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 11, 15, 14, pv[0], pv[1])
    c.shadow_rect(18, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Authentic Bright-Yellow Japanese Kei-Car License Plate (x=1..14, y=3..12) ---
    # Outer dark stamped metal plate border
    c.stroke_rect(1, 3, 14, 11, dw[2])
    c.hline(2, 13, 12, dw[0])          # 1px 3/4 bottom stamped steel thickness shadow

    # Vibrant Yellow Kei-Car Enamel Face (x=2..13, y=4..10) + embossed outer rim
    c.fill_rect(2, 4, 13, 10, yl[5])
    c.hline(2, 13, 4, yl[5])
    c.set(2, 4, wh[6])                 # top-left glossy enamel specular glint
    c.vline(13, 5, 10, yl[4])
    # 1px front lower stamped metal lip (y=11)
    c.hline(2, 13, 11, or_[4])
    c.hline(3, 11, 11, yl[4])

    # Twin top mounting bolt holes (x=4 and x=11, y=4)
    c.set(4, 4, st[3])
    c.set(11, 4, st[3])

    # Top header row: Prefecture kanji + "580" kei class code in crisp dark kuro ink (y=5)
    c.hline(5, 7, 5, kr[1])
    c.hline(9, 10, 5, kr[2])

    # Main registration row (y=7..9): tiny hiragana on left (x=3) + bold 4-digit "88-23" with hyphen!
    c.set(3, 8, kr[1])                 # hiragana character (あ/わ)
    # Left 2 digits (x=5..7, y=7..9)
    c.vline(5, 7, 9, kr[1])
    c.vline(7, 7, 9, kr[1])
    c.set(7, 8, yl[4])
    # Center hyphen (x=8..9, y=8)
    c.set(8, 8, kr[2])
    # Right 2 digits (x=10..12, y=7..9)
    c.vline(10, 7, 9, kr[1])
    c.vline(12, 7, 9, kr[1])
    c.set(10, 8, yl[4])

    # --- RIGHT: Authentic White Japanese Regular Passenger License Plate (x=17..30, y=3..12) ---
    # Outer cool-steel stamped plate border
    c.stroke_rect(17, 3, 30, 11, tl[1])
    c.hline(18, 29, 12, tl[0])         # 1px 3/4 bottom metal thickness shadow

    # Crisp White Enamel Plate Face (x=18..29, y=4..10)
    c.fill_rect(18, 4, 29, 10, wh[6])
    c.vline(29, 5, 10, cw[4])
    c.hline(18, 29, 10, wh[5])
    # 1px front lower stamped white metal lip (y=11)
    c.hline(18, 29, 11, cw[3])
    c.hline(19, 27, 11, cw[4])

    # Authentic Silver Aluminum Fuuin (封印) Seal Cap on top-left bolt (x=20, y=4) + right bolt (x=27, y=4)!
    c.set(20, 4, st[5])
    c.set(19, 4, cw[4])
    c.set(27, 4, st[3])

    # Top header row: Prefecture kanji + "300" class code in authentic dark Japanese plate green (y=5)
    c.hline(21, 23, 5, gr[2])
    c.hline(25, 26, 5, gr[3])

    # Main registration row (y=7..9): green hiragana (x=19) + bold dark-green 4-digit "16-45"!
    c.set(19, 8, gr[2])                # green hiragana character
    # Left 2 digits (x=21..23, y=7..9)
    c.vline(21, 7, 9, gr[2])
    c.vline(23, 7, 9, gr[2])
    c.set(21, 8, wh[5])
    # Center hyphen (x=24, y=8)
    c.set(24, 8, gr[3])
    # Right 2 digits (x=26..28, y=7..9)
    c.vline(26, 7, 9, gr[2])
    c.vline(28, 7, 9, gr[2])
    c.set(28, 8, wh[5])

    c.save("jp-j16-plate-kei-white")


# ==============================================================================
# 4. jp-j16-gas-jerry-funnel (32x16, 2x1, Class C)
# Compact red steel emergency gasoline jerrycan beside a silver wrench set and
# orange plastic funnel.
# ==============================================================================
def gen_gas_jerry_funnel() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 12, 13, 14, pv[0], pv[1])
    c.shadow_rect(14, 12, 22, 14, pv[0], pv[1])
    c.shadow_oval(27.0, 13.4, 3.8, 1.5, pv[0], pv[1])

    # --- LEFT: Compact Red Steel Emergency Gasoline Jerrycan (x=1..12, y=1..13) ---
    # Twin steel top carry handle bars (x=5..10, y=1..3) + brass screw nozzle cap on left (x=2..4, y=2..4)
    c.hline(5, 10, 1, mp[2])
    c.hline(5, 10, 2, rd[4])
    c.set(5, 3, rd[3])
    c.set(10, 3, mp[2])
    # Gleaming brass/silver screw filler cap with breather knob (x=2..4, y=2..4)
    c.fill_rect(2, 2, 4, 3, yl[5])
    c.set(2, 2, wh[6])
    c.set(4, 3, or_[4])
    c.hline(2, 4, 4, st[3])

    # Outer crimson-maple steel contour of 3/4 boxy jerrycan (x=1..12, y=4..13)
    c.hline(2, 11, 4, mp[2])
    c.vline(1, 5, 12, mp[1])
    c.vline(12, 5, 12, mp[0])
    c.hline(2, 11, 13, mp[0])

    # 3/4 Top Steel Deck of Jerrycan (x=2..11, y=5..6) + 1px sunlit front shoulder seam (y=6)
    c.hline(2, 11, 5, rd[4])
    c.hline(2, 11, 6, rd[5])
    c.set(3, 5, wh[6])                 # glossy red enamel top highlight

    # Front Steel Body (x=2..11, y=7..12) with classic stamped X-rib stiffening panel & hazard sticker!
    c.fill_rect(2, 7, 11, 12, rd[3])
    c.vline(2, 7, 12, rd[4])           # sunlit left corner chamfer
    c.vline(11, 7, 12, mp[2])          # shaded right steel wall

    # Embossed X-stiffening ribs + yellow/white "火気厳禁" hazard badge (x=4..9, y=8..11)
    c.stroke_rect(4, 8, 9, 11, mp[2])
    c.set(4, 8, rd[5])
    c.set(5, 9, rd[4])
    c.set(8, 9, rd[4])
    c.set(9, 8, rd[4])
    c.hline(6, 7, 9, yl[5])            # bright yellow safety warning label
    c.hline(6, 7, 10, wh[6])

    # --- CENTER: Gleaming Silver Mechanic Wrench Set (x=14..21, y=3..13) ---
    # 1) Larger Chrome Open-End Spanner Wrench (x=14..17, y=3..13)
    # Top C-shaped open wrench jaw with genuine transparent notch at (15, 3)!
    c.set(14, 3, st[5])
    c.set(16, 3, st[4])
    c.set(14, 4, wh[6])
    c.hline(14, 16, 4, st[5])
    c.set(14, 4, wh[6])
    c.set(17, 4, st[1])
    # Slim brushed chrome handle shaft (x=15..16, y=5..10)
    c.vline(14, 5, 10, st[2])
    c.vline(15, 5, 10, cw[5])
    c.vline(16, 5, 10, st[4])
    c.vline(17, 5, 10, st[1])
    # Bottom ring-end box spanner head (x=14..16, y=11..13)
    c.fill_rect(14, 11, 16, 12, st[5])
    c.set(15, 12, kr[2])               # 12-point ring hole center
    c.hline(14, 16, 13, st[1])

    # 2) Smaller Offset Combination Wrench beside it (x=18..21, y=5..13)
    c.set(19, 5, wh[6])
    c.set(21, 5, st[4])
    c.hline(19, 21, 6, st[5])
    c.vline(19, 7, 11, st[5])
    c.vline(20, 7, 11, st[3])
    c.vline(18, 6, 12, st[1])
    c.vline(21, 6, 12, st[1])
    c.hline(19, 20, 12, cw[5])
    c.hline(19, 20, 13, st[1])

    # --- RIGHT: Bright Orange Plastic Fuel Funnel (x=23..30, y=4..13) ---
    # Wide 3/4 elliptical orange funnel bowl at upper-left (x=23..29, y=4..8)
    c.hline(24, 28, 4, or_[2])
    c.hline(23, 29, 5, or_[5])
    c.set(23, 5, or_[2])
    c.set(29, 5, or_[1])
    c.set(24, 5, wh[6])                # bright plastic rim glint
    # Recessed dark orange inner funnel cone opening (x=24..28, y=6..7)
    c.fill_rect(24, 6, 28, 7, or_[2])
    c.hline(25, 27, 6, or_[1])         # deep throat shadow inside funnel
    c.set(23, 6, or_[4])               # tiny side hang-tab handle on left rim!
    c.set(22, 6, or_[3])
    c.set(22, 7, or_[1])
    c.set(29, 6, or_[1])
    c.set(29, 7, or_[1])
    # Front sunlit 3/4 rim of funnel mouth (y=8)
    c.hline(24, 28, 8, or_[5])
    c.set(23, 8, or_[2])
    c.set(29, 8, or_[1])

    # Conical tapered funnel body narrowing into angled pouring spout (y=9..13)
    c.hline(24, 28, 9, or_[4])
    c.set(24, 9, or_[5])
    c.set(28, 9, or_[2])
    c.hline(25, 28, 10, or_[4])
    c.set(28, 10, or_[2])
    # Narrow angled spout tip reaching bottom-right (x=26..30, y=11..13)
    c.hline(26, 29, 11, or_[4])
    c.set(26, 11, or_[5])
    c.set(29, 11, or_[1])
    c.hline(27, 30, 12, or_[3])
    c.set(27, 12, or_[5])
    c.set(30, 12, or_[1])
    c.hline(28, 30, 13, or_[0])

    c.save("jp-j16-gas-jerry-funnel")


# ==============================================================================
# 5. jp-j16-spare-tire-jack (32x16, 2x1, Class C)
# Black rubber spare car tire lying beside a red scissor car jack and folded
# orange warning triangle.
# ==============================================================================
def gen_spare_tire_jack() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.8, 13.5, 5.8, 1.6, pv[0], pv[1])
    c.shadow_rect(14, 12, 22, 14, pv[0], pv[1])
    c.shadow_rect(23, 11, 31, 14, pv[0], pv[1])

    # --- LEFT: Black Rubber Spare Car Tire Lying Flat in 3/4 View (x=1..12, y=3..13) ---
    # 3/4 Elliptical rubber tire top sidewall (x=1..12, y=3..10)
    c.hline(4, 9, 3, kr[1])
    c.hline(2, 11, 4, kr[3])
    c.set(2, 4, kr[1])
    c.set(11, 4, kr[0])
    c.fill_rect(1, 5, 12, 9, kr[2])
    c.vline(1, 5, 9, kr[1])
    c.vline(12, 5, 9, kr[0])

    # Sunlit top-left rubber sidewall sheen
    c.hline(3, 7, 4, kr[4])
    c.vline(2, 5, 8, kr[3])
    c.set(3, 5, kr[4])

    # Recessed 5-Lug Silver Steel/Alloy Wheel Rim Hub inside tire (x=4..9, y=5..8)
    c.fill_rect(4, 5, 9, 8, st[4])
    c.hline(5, 8, 5, cw[5])
    c.set(5, 5, wh[6])                 # bright alloy rim glint
    c.set(4, 5, kr[1])
    c.set(9, 5, kr[1])
    c.set(4, 8, kr[1])
    c.set(9, 8, kr[1])
    # Dark center axle bore + lug nut dots
    c.fill_rect(6, 6, 7, 7, kr[1])
    c.set(5, 7, st[2])
    c.set(8, 7, st[2])
    c.hline(5, 8, 8, st[5])

    # Front 3/4 Rubber Tire Tread Thickness with Molded Tread Blocks! (y=10..13)
    c.hline(2, 11, 10, kr[3])          # crisp front sidewall shoulder edge
    c.fill_rect(2, 11, 11, 12, kr[1])
    c.set(1, 10, kr[0])
    c.set(12, 10, kr[0])
    # Chunky vertical tire tread grooves across front cylinder wall
    for tx in (3, 5, 7, 9):
        c.vline(tx, 11, 12, kr[2])
        c.vline(tx + 1, 11, 12, kr[0])
    c.hline(3, 10, 13, kr[0])

    # --- CENTER: Red Pantograph Scissor Car Jack (x=14..22, y=4..13) ---
    # Dark steel notched saddle lift pad at top apex (x=17..19, y=4..5)
    c.hline(17, 19, 4, kr[3])
    c.set(17, 4, st[5])
    c.hline(17, 19, 5, kr[1])

    # Diamond-shaped crimson steel scissor linkage arms with hollow center gap! (y=6..11)
    # Upper-left & upper-right arms (y=6..8)
    c.set(16, 6, rd[4])
    c.set(17, 6, rd[3])
    c.set(19, 6, rd[3])
    c.set(20, 6, mp[2])

    c.set(15, 7, rd[5])
    c.set(16, 7, rd[3])
    c.set(20, 7, rd[3])
    c.set(21, 7, mp[1])

    # Central horizontal threaded steel lead-screw & crank eyelet across widest vertices (x=14..22, y=8..9)
    c.hline(14, 22, 8, st[4])
    c.set(14, 8, wh[6])                # silver crank hook loop on left
    c.set(15, 8, rd[4])                # left hinge knuckle
    c.set(21, 8, rd[3])                # right hinge knuckle
    c.set(22, 8, st[5])                # screw shaft nut on right
    c.hline(16, 20, 9, st[2])          # threaded lead-screw shadow

    # Lower-left & lower-right scissor arms converging to base (y=10..11)
    c.set(15, 10, rd[4])
    c.set(16, 10, rd[3])
    c.set(20, 10, rd[2])
    c.set(21, 10, mp[1])

    c.set(16, 11, rd[3])
    c.set(17, 11, mp[2])
    c.set(19, 11, rd[2])
    c.set(20, 11, mp[1])

    # Heavy flared crimson-and-steel ground base plate (x=15..21, y=12..13)
    c.hline(15, 21, 12, rd[4])
    c.hline(16, 20, 12, st[3])
    c.hline(15, 21, 13, mp[0])

    # --- RIGHT: Folded Orange Emergency Warning Triangle Case / Compact Reflector (x=24..30, y=5..13) ---
    # Sleek heavy-duty orange plastic storage case & folded reflector strip lying at 3/4 angle!
    c.stroke_rect(24, 5, 30, 12, or_[1])
    c.hline(25, 29, 13, kr[0])
    # 3/4 Top orange case face (x=25..29, y=6..10)
    c.fill_rect(25, 6, 29, 10, or_[4])
    c.hline(25, 29, 6, or_[5])
    c.set(25, 6, wh[6])
    # Printed reflective red/yellow warning triangle emblem on case lid (x=26..28, y=7..9)
    c.set(27, 7, rd[5])
    c.hline(26, 28, 8, rd[4])
    c.set(27, 8, yl[5])                # bright yellow reflective triangle center!
    c.hline(26, 28, 9, rd[4])
    # Black rubber end caps & 1px front case seam (y=11..12)
    c.hline(25, 29, 11, or_[3])
    c.hline(24, 30, 12, kr[1])         # black weighted base bracket tucked underneath
    c.set(25, 12, kr[3])

    c.save("jp-j16-spare-tire-jack")


# ==============================================================================
# 6. jp-j16-bicycle-lock-pm (32x16, 2x1, Class C)
# Coiled blue bicycle chain lock beside a compact silver hand tire pump and red
# clip-on tail light.
# ==============================================================================
def gen_bicycle_lock_pm() -> None:
    c = Canvas(32, 16)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.8, 13.4, 5.6, 1.5, pv[0], pv[1])
    c.shadow_rect(14, 12, 23, 14, pv[0], pv[1])
    c.shadow_oval(27.5, 13.2, 3.0, 1.3, pv[0], pv[1])

    # --- LEFT: Coiled Blue Vinyl-Sleeved Bicycle Chain Lock (x=1..12, y=4..13) ---
    # Double-looped 3/4 oval blue cable/chain ring with genuine TRANSPARENT center hole (x=5..8, y=8..9)!
    c.hline(4, 9, 4, nv[1])
    c.hline(3, 10, 5, bl[5])
    c.set(2, 5, nv[1])
    c.set(11, 5, nv[0])
    c.set(4, 5, gl[6])                 # glossy vinyl sleeve top highlight

    c.hline(2, 11, 6, bl[4])
    c.set(1, 6, nv[1])
    c.set(12, 6, nv[0])
    c.hline(4, 9, 6, bl[3])            # inner second coil crease
    c.set(5, 6, bl[5])

    # Row y=7: inner hole top rim
    c.set(1, 7, nv[1])
    c.hline(2, 3, 7, bl[5])
    c.set(4, 7, nv[1])
    c.hline(5, 8, 7, nv[1])            # top border around open center hole
    c.set(9, 7, bl[3])
    c.hline(10, 11, 7, bl[4])
    c.set(12, 7, nv[0])

    # Rows y=8..9: genuine TRANSPARENT hole at x=5..8!
    for ry in (8, 9):
        c.set(1, ry, nv[1])
        c.set(2, ry, bl[5] if ry == 8 else bl[4])
        c.set(3, ry, bl[3])
        c.set(4, ry, nv[0])
        # x=5..8 stays TRANSPARENT!
        c.set(9, ry, nv[1])
        c.set(10, ry, bl[4])
        c.set(11, ry, bl[3])
        c.set(12, ry, nv[0])

    # Bottom coils + Heavy Black-and-Brass Key Cylinder Lock Head at bottom-right (y=10..13)
    c.set(1, 10, nv[0])
    c.hline(2, 4, 10, bl[4])
    c.hline(5, 8, 10, bl[5])           # sunlit front inner rim of lower coil
    c.hline(2, 8, 11, bl[3])
    c.hline(3, 8, 12, nv[0])

    # Chunky black/silver cylinder lock head (x=8..12, y=10..12)
    c.fill_rect(8, 10, 11, 12, kr[2])
    c.set(8, 10, st[5])                # chrome shackle collar
    c.set(9, 10, kr[4])
    c.set(11, 11, yl[5])               # gleaming brass keyhole face on end!
    c.set(12, 11, kr[0])
    c.hline(8, 11, 13, kr[0])

    # --- CENTER: Compact Silver Aluminum Hand Tire Pump + Air Hose (x=14..22, y=1..13) ---
    # Ergonomic black T-handle at top (x=15..19, y=1..2)
    c.hline(15, 19, 1, kr[3])
    c.set(16, 1, kr[5])
    c.hline(15, 19, 2, kr[1])
    # Thin chrome inner piston rod (x=17, y=3)
    c.set(17, 3, wh[6])
    c.set(16, 3, st[2])

    # Sleek cylindrical brushed-silver aluminum pump barrel (x=16..18, y=4..11)
    c.hline(16, 18, 4, kr[2])          # top barrel collar
    for py in range(5, 12):
        c.set(15, py, st[1])
        c.set(16, py, wh[6] if py < 9 else cw[5])  # sharp cylinder highlight
        c.set(17, py, st[5])
        c.set(18, py, st[3])
        c.set(19, py, st[1])
    c.set(17, 7, bl[4])                # tiny blue brand band on pump barrel

    # Black fold-out foot step base (x=14..19, y=12..13)
    c.hline(14, 19, 12, kr[2])
    c.set(15, 12, kr[4])
    c.hline(14, 19, 13, kr[0])

    # Flexible black rubber air hose looping up on right with brass valve chuck (x=20..22, y=7..12)
    c.set(20, 11, kr[2])
    c.set(21, 11, kr[1])
    c.vline(22, 8, 10, kr[2])
    c.set(21, 7, kr[3])
    c.set(20, 8, yl[5])                # brass tire-valve chuck head!
    c.set(20, 9, kr[1])

    # --- RIGHT: Red Clip-On LED Bicycle Tail Light (x=24..30, y=6..12) ---
    # Black silicone seatpost strap loop at left/back (x=24..26, y=8..11)
    c.vline(24, 8, 10, kr[2])
    c.set(25, 8, kr[3])
    c.set(25, 11, kr[1])

    # Jewel-like ruby-red translucent 3/4 LED capsule housing (x=25..30, y=6..12)
    c.hline(26, 29, 6, mp[1])
    c.vline(25, 7, 11, kr[1])
    c.vline(30, 7, 11, mp[0])
    c.hline(26, 29, 12, mp[0])

    c.fill_rect(26, 7, 29, 11, rd[3])
    c.hline(26, 29, 7, rd[4])
    # Three bright glowing internal LED optic emitters!
    c.set(27, 8, wh[6])
    c.set(28, 8, rd[5])
    c.set(27, 9, rd[5])
    c.set(28, 9, or_[5])
    c.set(27, 10, rd[4])
    c.hline(26, 29, 11, mp[2])         # 1px lower bezel thickness

    c.save("jp-j16-bicycle-lock-pm")


# ==============================================================================
# 7. jp-j16-car-wash-bucket (32x16, 2x1, Class C)
# Blue plastic car-wash bucket filled with soapy suds, yellow sponge, microfiber
# cloth and tire-shine spray.
# ==============================================================================
def gen_car_wash_bucket() -> None:
    c = Canvas(32, 16)
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl_ = P["teal"]
    rd = P["red"]
    kr = P["kuro"]
    st = P["steel"]
    dw = P["darkwood"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(6.5, 13.5, 5.5, 1.6, pv[0], pv[1])
    c.shadow_rect(13, 12, 19, 14, pv[0], pv[1])
    c.shadow_rect(20, 12, 26, 14, pv[0], pv[1])
    c.shadow_oval(28.5, 13.4, 2.5, 1.3, pv[0], pv[1])

    # --- LEFT: Blue Plastic Car-Wash Bucket Brimming with Fluffy White Soapy Suds (x=1..12, y=2..13) ---
    # Mound of fluffy white & pale-aqua soap bubbles foaming above rim (x=2..11, y=2..6)
    c.hline(4, 9, 2, cw[3])
    c.hline(3, 10, 3, wh[6])
    c.set(2, 4, cw[2])
    c.set(11, 4, cw[2])
    c.fill_rect(3, 4, 10, 5, wh[6])
    # Individual round soap-bubble shading & aqua sparkle accents
    c.set(5, 3, wh[6])
    c.set(7, 3, cw[4])
    c.set(4, 5, cw[4])
    c.set(6, 4, gl[6])
    c.set(8, 5, cw[4])
    c.set(9, 4, wh[6])

    # 3/4 Elliptical Blue Plastic Bucket Lip Rim (x=1..12, y=5..7)
    c.set(1, 5, nv[1])
    c.set(12, 5, nv[0])
    c.set(1, 6, bl[5])
    c.set(2, 6, gl[5])
    c.hline(3, 10, 6, bl[5])           # crisp front bucket rim curving below suds!
    c.set(5, 6, wh[6])                 # soap suds spilling slightly over front lip!
    c.set(6, 6, cw[5])
    c.set(11, 6, bl[3])
    c.set(12, 6, nv[0])

    # Tapered Blue Cylindrical Bucket Body (x=2..11, y=7..13) + white wire bail handle!
    c.fill_rect(3, 7, 10, 12, bl[4])
    c.vline(2, 7, 12, nv[1])
    c.vline(11, 7, 12, nv[0])
    c.vline(3, 7, 12, gl[5])           # sunlit left plastic cylinder highlight
    c.vline(4, 7, 12, bl[5])
    c.vline(9, 7, 12, bl[3])
    c.vline(10, 7, 12, bl[2])
    c.hline(3, 10, 13, nv[0])

    # Curved white/silver metal bail handle resting across lower front of bucket (y=8..10)
    c.set(2, 8, st[5])
    c.set(3, 9, cw[5])
    c.hline(4, 8, 10, wh[6])           # white plastic grip sleeve on bucket wire handle!
    c.set(9, 9, cw[4])
    c.set(10, 8, st[4])

    # --- CENTER-LEFT: Plump Yellow Car-Wash Foam Sponge (x=13..18, y=8..13) ---
    c.hline(14, 17, 8, dw[2])
    c.vline(13, 9, 12, dw[2])
    c.vline(18, 9, 12, dw[1])
    c.hline(14, 17, 13, dw[1])
    # 3/4 Top porous yellow sponge face (y=9..10) + 2px warm golden front thickness (y=11..12)
    c.fill_rect(14, 9, 17, 10, yl[5])
    c.set(14, 9, wh[6])                # tiny white soap-foam dot on sponge
    c.set(16, 10, or_[4])              # porous sponge texture dimple
    c.hline(14, 17, 11, yl[4])
    c.hline(14, 17, 12, or_[4])
    c.set(15, 11, yl[5])

    # --- CENTER-RIGHT: Folded Teal Microfiber Detailing Cloth (x=20..25, y=8..13) ---
    c.stroke_rect(20, 8, 25, 12, tl_[1])
    c.hline(21, 24, 13, tl_[0])
    # Soft plush folded cloth top plane (y=9..10) + double-layered towel front fold edge (y=11..12)
    c.fill_rect(21, 9, 24, 10, tl_[4])
    c.hline(21, 23, 9, tl_[5])
    c.hline(21, 24, 11, tl_[3])
    c.set(22, 12, tl_[5])              # visible folded towel hem layers
    c.set(23, 12, tl_[4])

    # --- FAR-RIGHT: Tire-Shine Trigger Spray Bottle (x=26..30, y=2..13) ---
    # Red-and-white trigger sprayer nozzle head at top (x=26..30, y=2..5)
    c.hline(27, 29, 2, rd[4])
    c.set(26, 3, wh[6])                # front spray nozzle tip pointing left!
    c.hline(27, 29, 3, wh[6])
    c.set(30, 3, rd[2])
    c.set(27, 4, rd[4])                # red squeeze trigger lever!
    c.hline(28, 29, 4, cw[4])
    c.hline(28, 29, 5, rd[3])          # red screw neck collar

    # Sleek black plastic spray bottle body with bright yellow/red tire-shine graphic (x=27..30, y=6..13)
    c.fill_rect(27, 6, 30, 12, kr[2])
    c.vline(27, 6, 12, kr[4])          # glossy left bottle contour sheen
    c.vline(30, 6, 12, kr[0])
    c.hline(27, 30, 13, kr[0])
    # Vibrant yellow & red "TIRE SHINE" label band (y=8..10)
    c.hline(28, 29, 8, yl[5])
    c.hline(28, 29, 9, rd[4])
    c.hline(28, 29, 10, kr[3])

    c.save("jp-j16-car-wash-bucket")


# ==============================================================================
# 8. jp-j16-road-flare-cone (32x16, 2x1, Class C)
# Japanese emergency red road flare tube, reflective safety triangle and glowing
# red traffic wand baton.
# ==============================================================================
def gen_road_flare_cone() -> None:
    c = Canvas(32, 16)
    rd = P["red"]
    mp = P["maple"]
    or_ = P["orange"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_oval(4.0, 13.4, 2.8, 1.3, pv[0], pv[1])
    c.shadow_rect(9, 12, 22, 14, pv[0], pv[1])
    c.shadow_oval(27.0, 13.4, 3.4, 1.4, pv[0], pv[1])

    # --- LEFT: Japanese Passenger-Car Emergency Red Road Flare Tube / Hatsuentou (x=2..6, y=4..13) ---
    # Ribbed red ignition cap with 3/4 top rim (x=2..6, y=4..6)
    c.hline(3, 5, 4, rd[5])
    c.set(3, 4, wh[6])
    c.fill_rect(2, 5, 6, 6, rd[4])
    c.vline(2, 5, 12, mp[1])
    c.vline(6, 5, 12, mp[0])
    c.set(3, 5, rd[5])

    # Classic white center label cylinder with red Japanese "発炎筒" markings (y=7..10)
    c.fill_rect(3, 7, 5, 10, wh[6])
    c.vline(5, 7, 10, cw[3])           # 3/4 cylinder shading on right
    c.set(4, 8, rd[4])                 # red vertical kanji marking
    c.set(4, 9, rd[3])

    # Lower crimson flare body & base cap (y=11..13)
    c.hline(3, 5, 11, rd[4])
    c.hline(3, 5, 12, rd[3])
    c.set(5, 12, mp[2])
    c.hline(3, 5, 13, mp[0])

    # --- CENTER: Reflective Emergency Highway Safety Warning Triangle (x=9..21, y=2..13) ---
    # Unmistakable open hollow equilateral red/orange reflective triangle on dark splayed legs!
    # Apex (x=15, y=2..3)
    c.set(15, 2, mp[1])
    c.hline(14, 16, 3, rd[5])
    c.set(14, 3, mp[1])
    c.set(16, 3, mp[1])

    # Sloped reflective crimson-orange triangle arms + genuine TRANSPARENT hollow interior!
    # y=4
    c.set(13, 4, mp[1])
    c.hline(14, 16, 4, rd[4])
    c.set(15, 4, or_[5])
    c.set(17, 4, mp[1])
    # y=5
    c.set(13, 5, mp[1])
    c.set(14, 5, rd[5])
    c.set(15, 5, yl[5])                # inner fluorescent amber apex highlight
    c.set(16, 5, rd[4])
    c.set(17, 5, mp[1])
    # y=6 (inner hollow begins at x=15)
    c.set(12, 6, mp[1])
    c.set(13, 6, rd[5])
    c.set(14, 6, or_[5])
    # x=15 TRANSPARENT!
    c.set(16, 6, or_[4])
    c.set(17, 6, rd[3])
    c.set(18, 6, mp[0])
    # y=7 (hollow x=14..16)
    c.set(11, 7, mp[1])
    c.set(12, 7, rd[5])
    c.set(13, 7, or_[5])
    # x=14..16 TRANSPARENT!
    c.set(17, 7, or_[4])
    c.set(18, 7, rd[3])
    c.set(19, 7, mp[0])
    # y=8 (hollow x=14..16)
    c.set(11, 8, mp[1])
    c.set(12, 8, rd[4])
    c.set(13, 8, or_[5])
    # x=14..16 TRANSPARENT!
    c.set(17, 8, or_[4])
    c.set(18, 8, rd[3])
    c.set(19, 8, mp[0])
    # y=9 (hollow x=13..17)
    c.set(10, 9, mp[1])
    c.set(11, 9, rd[5])
    c.set(12, 9, yl[5])
    # x=13..17 TRANSPARENT!
    c.set(18, 9, or_[4])
    c.set(19, 9, rd[3])
    c.set(20, 9, mp[0])
    # y=10: horizontal reflective base bar of triangle!
    c.set(9, 10, mp[1])
    c.hline(10, 20, 10, or_[5])
    c.hline(12, 18, 10, yl[5])
    c.set(21, 10, mp[0])
    # y=11: outer crimson bottom reflector strip
    c.set(9, 11, mp[1])
    c.hline(10, 20, 11, rd[4])
    c.set(21, 11, mp[0])
    # y=12..13: heavy black steel cross-stand support legs at left, center-bracket & right!
    c.hline(10, 20, 12, mp[0])
    c.hline(14, 16, 12, kr[2])         # center pivot clamp
    c.hline(9, 11, 13, kr[1])          # left rubber foot
    c.set(10, 12, kr[3])
    c.hline(19, 21, 13, kr[1])         # right rubber foot
    c.set(20, 12, kr[2])

    # --- RIGHT: Glowing Red Traffic Control Wand Baton / Yuudoutou (x=24..29, y=1..13) ---
    # Diagonal/upright-tilted luminous red traffic marshal baton!
    # White protective tip cap at top (x=26..28, y=1)
    c.hline(26, 28, 1, wh[6])
    c.set(28, 1, cw[3])

    # Glowing translucent vermilion-red LED light wand tube (x=25..29, y=2..8)
    for wy in range(2, 9):
        c.set(25, wy, rd[3])
        c.set(26, wy, rd[5])
        c.set(27, wy, wh[6] if wy % 2 == 0 else yl[5])  # bright internal LED core!
        c.set(28, wy, or_[5])
        c.set(29, wy, mp[2])

    # Brushed silver collar guard ring (x=25..29, y=9)
    c.hline(25, 29, 9, st[4])
    c.set(26, 9, wh[6])
    c.set(29, 9, st[1])

    # Black knurled grip handle with red power switch & wrist strap loop (x=26..29, y=10..13)
    c.fill_rect(26, 10, 28, 12, kr[2])
    c.vline(25, 10, 12, kr[1])
    c.vline(29, 10, 12, kr[0])
    c.set(27, 10, rd[4])               # tiny red power button on grip
    c.set(26, 11, kr[4])
    c.hline(26, 28, 13, kr[0])
    c.set(29, 13, cw[3])               # white nylon wrist cord loop peeking at pommel

    c.save("jp-j16-road-flare-cone")


# ==============================================================================
# 9. jp-j16-dashcam-etc-box (32x16, 2x1, Class C)
# Compact Japanese ETC toll card reader with blue IC card beside a tiny
# dashboard camera and air freshener.
# ==============================================================================
def gen_dashcam_etc_box() -> None:
    c = Canvas(32, 16)
    kr = P["kuro"]
    st = P["steel"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    tl_ = P["teal"]
    gr = P["green"]
    or_ = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 11, 13, 14, pv[0], pv[1])
    c.shadow_rect(15, 11, 24, 14, pv[0], pv[1])
    c.shadow_oval(28.0, 13.3, 3.0, 1.4, pv[0], pv[1])

    # --- LEFT: Compact Japanese ETC Toll Card Reader + Blue ETC IC Card (x=1..12, y=4..13) ---
    # Sleek charcoal 3/4 automotive ETC reader unit (x=1..12, y=4..10)
    c.hline(2, 11, 4, kr[1])
    c.vline(1, 5, 10, kr[1])
    c.vline(12, 5, 10, kr[0])

    # 3/4 Top Reader Casing (x=2..11, y=5..8)
    c.fill_rect(2, 5, 11, 8, kr[3])
    c.hline(2, 11, 5, kr[4])           # sunlit back-top bevel
    c.set(3, 5, kr[5])
    # Glowing green "CARD OK" status LED + iconic orange/white "ETC" logo badge on top!
    c.set(3, 7, gr[5])                 # bright emerald status indicator LED
    c.hline(6, 9, 6, or_[4])           # orange ETC logo stripe
    c.set(7, 7, wh[6])
    c.set(8, 7, cw[4])
    c.hline(2, 11, 8, kr[4])           # 1px front top casing ridge

    # Front card-slot bezel of ETC unit (y=9..10)
    c.hline(2, 11, 9, kr[1])           # recessed dark card-insertion slot!
    c.set(2, 9, kr[2])
    c.set(11, 9, kr[2])
    c.set(10, 9, st[4])                # tiny silver eject button on right of slot

    # Authentic Cobalt-Blue Japanese ETC IC Card protruding forward from slot! (x=4..9, y=9..13)
    c.fill_rect(4, 9, 9, 12, bl[4])
    c.vline(3, 10, 12, nv[1])
    c.vline(10, 10, 12, nv[0])
    c.hline(4, 9, 9, bl[5])
    c.set(5, 10, wh[6])                # white "ETC" print on protruding blue card
    c.set(6, 10, yl[5])                # gold IC contact arrow accent
    c.hline(4, 9, 12, bl[3])           # 1px card front PVC edge
    c.hline(4, 9, 13, nv[0])

    # --- CENTER: Tiny Dashboard Camera / Drive Recorder (x=14..23, y=2..12) ---
    # Windshield suction cup & ball-joint neck mount at top (x=17..20, y=2..5)
    c.hline(17, 20, 2, kr[3])
    c.set(18, 2, kr[5])
    c.hline(17, 20, 3, kr[1])
    c.vline(18, 4, 5, st[4])
    c.vline(19, 4, 5, kr[2])

    # Compact rectangular 3/4 dashcam body (x=14..23, y=5..12)
    c.hline(15, 22, 5, kr[1])
    c.vline(14, 6, 11, kr[1])
    c.vline(23, 6, 11, kr[0])
    c.hline(15, 22, 12, kr[0])

    # 2px 3/4 dark-titanium top housing plane (y=6..7) + front face (y=8..11)
    c.hline(15, 22, 6, st[4])
    c.set(15, 6, wh[6])
    c.hline(15, 22, 7, kr[3])
    c.fill_rect(15, 8, 22, 11, kr[2])
    c.vline(15, 7, 11, kr[3])
    c.set(15, 8, rd[4])                # tiny red REC status LED on front left!

    # Prominent circular wide-angle glass camera lens barrel (x=17..21, y=7..11)
    c.hline(18, 20, 7, st[5])          # silver lens ring top
    c.hline(18, 20, 11, st[3])         # silver lens ring bottom
    c.vline(17, 8, 10, st[5])          # silver lens ring left
    c.vline(21, 8, 10, st[2])          # silver lens ring right
    # Deep coated blue-black optical glass + crisp top-left white specular reflection!
    c.fill_rect(18, 8, 20, 10, gl[1])
    c.set(18, 8, wh[6])
    c.set(19, 9, gl[4])
    c.set(20, 10, gl[3])

    # --- RIGHT: Glass Jar Dashboard Car Air Freshener (x=25..30, y=4..13) ---
    # 3/4 Elliptical Vented Silver Aroma Cap at top (x=25..30, y=4..6)
    c.hline(26, 29, 4, cw[4])
    c.hline(25, 30, 5, wh[6])
    c.set(25, 5, st[2])
    c.set(30, 5, st[1])
    c.set(27, 5, st[3])                # fragrance vent slit on lid
    c.set(29, 5, st[3])
    c.hline(26, 29, 6, cw[5])

    # Thick clear glass fragrance jar filled with aqua-mint gel (x=25..30, y=7..13)
    c.vline(25, 6, 12, gl[2])
    c.vline(30, 6, 12, gl[1])
    c.hline(26, 29, 13, gl[1])

    c.fill_rect(26, 7, 29, 12, tl_[4])
    c.hline(26, 29, 7, gl[6])          # clear glass shoulder meniscus
    c.vline(26, 7, 11, tl_[5])         # sunlit left glass refraction
    c.set(26, 7, wh[6])
    # Tiny crisp white perfume label on front of jar (x=27..28, y=9..10)
    c.fill_rect(27, 9, 28, 10, wh[6])
    c.set(28, 10, cw[4])
    c.hline(26, 29, 12, gl[5])         # thick heavy glass jar bottom base!

    c.save("jp-j16-dashcam-etc-box")


# ==============================================================================
# 10. jp-j16-tire-chock-oil (32x16, 2x1, Class C)
# Pair of yellow rubber truck wheel chocks beside a metallic 1L motor-oil can
# and shop rag.
# ==============================================================================
def gen_tire_chock_oil() -> None:
    c = Canvas(32, 16)
    yl = P["yellow"]
    or_ = P["orange"]
    dw = P["darkwood"]
    wd = P["wood"]
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    kr = P["kuro"]
    cr = P["cream"]
    pv = P["pavement"]

    # Ground contact shadows
    c.shadow_rect(2, 11, 14, 14, pv[0], pv[1])
    c.shadow_rect(15, 11, 24, 14, pv[0], pv[1])
    c.shadow_oval(27.8, 13.4, 3.4, 1.4, pv[0], pv[1])

    # --- LEFT: Pair of Heavy Yellow Molded Rubber Truck Wheel Chocks (x=1..13, y=4..13) ---
    # 1) Back-Left Yellow Wheel Chock Wedge (x=1..7, y=4..11)
    # High crest on left (x=2..3, y=4..5) sloping down-right in curved tire-cradle ramp (x=4..7, y=6..10)
    c.hline(2, 3, 4, dw[2])
    c.vline(1, 5, 10, dw[2])
    c.hline(2, 3, 5, yl[5])            # sunlit flat top crest of chock
    c.set(2, 5, wh[6])
    c.fill_rect(2, 6, 4, 10, yl[4])
    c.set(4, 5, dw[2])
    c.set(5, 6, dw[2])
    c.set(6, 7, dw[2])
    c.fill_rect(4, 7, 6, 10, yl[5])    # sloped front tire-contact ramp
    c.vline(2, 6, 10, or_[4])          # 3/4 left vertical side face of chock
    # Horizontal non-slip rubber tread ribs across sloped ramp
    c.hline(4, 5, 7, or_[3])
    c.hline(4, 6, 9, or_[3])
    c.set(7, 9, yl[4])
    c.set(7, 10, dw[1])
    c.hline(2, 6, 11, dw[1])

    # Braided yellow-and-black safety tether rope connecting the pair of wheel chocks!
    c.set(5, 11, yl[4])
    c.set(6, 12, kr[2])
    c.set(7, 12, yl[5])

    # 2) Front-Right Yellow Wheel Chock Wedge (x=7..13, y=6..13)
    c.hline(8, 9, 6, dw[2])
    c.vline(7, 7, 12, dw[2])
    c.hline(8, 9, 7, yl[5])            # sunlit top crest
    c.set(8, 7, wh[6])
    c.fill_rect(8, 8, 10, 12, yl[4])
    c.set(10, 7, dw[2])
    c.set(11, 8, dw[2])
    c.set(12, 9, dw[2])
    c.fill_rect(10, 9, 12, 12, yl[5])  # sloped curved tire-cradle ramp
    c.vline(8, 8, 12, or_[4])          # 3/4 left side wall
    # Non-slip horizontal tread ribs on ramp
    c.hline(10, 11, 9, or_[3])
    c.hline(10, 12, 11, or_[3])
    c.set(13, 11, yl[4])
    c.set(13, 12, dw[1])
    c.hline(8, 13, 13, dw[0])

    # --- CENTER-RIGHT: Metallic 1L Rectangular/Oval JDM Motor-Oil Tin Can (x=15..23, y=2..13) ---
    # Raised red plastic pour-spout cap on left of top lid (x=16..17, y=2..3)
    c.hline(16, 17, 2, rd[5])
    c.hline(16, 17, 3, rd[4])

    # Brushed Silver 3/4 Tin Can Top Deck (x=15..23, y=3..6)
    c.hline(18, 22, 3, st[2])
    c.fill_rect(16, 4, 22, 5, cw[5])
    c.vline(15, 4, 12, st[2])
    c.vline(23, 4, 12, st[1])
    c.set(18, 4, wh[6])                # gleaming tin lid highlight
    c.set(21, 4, st[4])                # recessed pull-ring outline on tin top
    c.hline(16, 22, 6, wh[6])          # crisp 1px front top crimped tin rim!

    # Lithographed Metallic Silver, Racing-Blue & Red 1L Motor-Oil Tin Body (x=16..22, y=7..12)
    c.fill_rect(16, 7, 22, 12, st[5])
    c.vline(16, 7, 12, cw[5])          # bright metallic left highlight
    c.vline(22, 7, 12, st[3])          # shaded right side wall
    # Bold JDM racing oil livery stripes (cobalt blue + crimson red + golden "5W-30" badge)
    c.hline(17, 21, 8, bl[4])
    c.set(17, 8, bl[5])
    c.hline(17, 21, 9, rd[4])
    c.set(17, 9, rd[5])
    c.hline(18, 20, 10, yl[5])         # gold synthetic viscosity emblem
    c.hline(16, 22, 12, cw[4])         # crimped bottom silver tin seam
    c.hline(16, 22, 13, st[1])

    # --- FAR-RIGHT: Mechanic's Crumpled Cotton Shop Rag with Oil Smudges (x=24..31, y=8..13) ---
    # Organic folded cream/kinari shop cloth resting on garage floor
    c.hline(26, 29, 8, wd[2])
    c.hline(25, 30, 9, cr[6])
    c.set(24, 10, wd[2])
    c.set(31, 10, wd[1])
    c.fill_rect(25, 10, 30, 12, cr[5])
    c.set(26, 9, wh[6])                # sunlit cloth fold crest
    c.set(28, 10, cr[3])               # soft fabric crease shadow
    c.set(25, 11, cr[6])
    # Realistic dark motor-oil grease smudges wiped onto the rag!
    c.set(27, 10, dw[2])
    c.set(28, 11, kr[2])
    c.set(29, 11, cr[4])
    c.set(24, 11, wd[2])
    c.set(31, 11, wd[1])
    c.hline(25, 30, 12, cr[3])
    c.hline(25, 30, 13, wd[1])

    c.save("jp-j16-tire-chock-oil")


# ==============================================================================
# QA 4x Preview Sheet Builder (with 1x corner thumbnails & clean grid)
# ==============================================================================
ITEMS = [
    ("jp-j16-wakaba-shoshin", 2, 1, "C"),
    ("jp-j16-helmet-gloves-m", 2, 1, "C"),
    ("jp-j16-plate-kei-white", 2, 1, "C"),
    ("jp-j16-gas-jerry-funnel", 2, 1, "C"),
    ("jp-j16-spare-tire-jack", 2, 1, "C"),
    ("jp-j16-bicycle-lock-pm", 2, 1, "C"),
    ("jp-j16-car-wash-bucket", 2, 1, "C"),
    ("jp-j16-road-flare-cone", 2, 1, "C"),
    ("jp-j16-dashcam-etc-box", 2, 1, "C"),
    ("jp-j16-tire-chock-oil", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 248
    cell_h = 204
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J16 Japanese Vehicles, Keitora & Cub Micro-Props - Batch j16_b10 (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 18 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 12
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j16-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_wakaba_shoshin()
    gen_helmet_gloves_m()
    gen_plate_kei_white()
    gen_gas_jerry_funnel()
    gen_spare_tire_jack()
    gen_bicycle_lock_pm()
    gen_car_wash_bucket()
    gen_road_flare_cone()
    gen_dashcam_etc_box()
    gen_tire_chock_oil()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
