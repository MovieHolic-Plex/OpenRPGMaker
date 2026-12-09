#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b07
(매점·급식실·식수대·중정 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (cute school bunnies inside rabbit hutch allowed!)
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
"""

from __future__ import annotations

import json
import math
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


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash noise in [0, 999]."""
    n = (x * 374761393 + y * 668265263 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0x7FFFFFFF) % 1000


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

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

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

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_oval(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        inner_col: RGBA,
        outer_col: RGBA | None = None,
    ) -> None:
        """Opaque 1- or 2-tier stepped ground contact shadow on empty pixels."""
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
                is_corner = (x in (x1, x2)) and (y in (y1, y2))
                if is_corner:
                    continue
                is_rim = x in (x1, x2) or y in (y1, y2)
                if is_rim and outer_col is not None:
                    self.set_if_empty(x, y, outer_col)
                else:
                    self.set_if_empty(x, y, inner_col)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)


# ==============================================================================
# Shared 3/4 Top-Plane, Masonry & Organic Foliage Helpers
# ==============================================================================
def _draw_top_plane(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    out: RGBA,
    dk: RGBA,
    md: RGBA,
    lt: RGBA,
    hi: RGBA,
    eave: RGBA,
    grain: bool = False,
) -> None:
    """
    Draws an orthographic 3/4 rectangular top plane (y1..y2-2),
    1px front bevel highlight at y2-1, and 1px overhang shadow at y2.
    """
    ty2 = y2 - 2
    for y in range(y1, ty2 + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y1:
                c.set(x, y, out)
            else:
                col = lt if (x + (y - y1) * 3 < x1 + (x2 - x1) * 0.68) else md
                if grain and (y - y1) % 2 == 1 and ((x + y * 5) % 8 in (0, 1)):
                    col = dk if col == md else md
                c.set(x, y, col)
    if x2 - x1 >= 6 and ty2 - y1 >= 3:
        c.hline(x1 + 1, x2 - 2, y1 + 1, hi)
        c.vline(x1 + 1, y1 + 1, ty2, hi)
    # Front bevel edge
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    # Overhang eave shadow
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


def _draw_running_brick_face(
    c: Canvas,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    seed: int = 0,
    sooty: bool = False,
) -> None:
    """Draws rich weathered Japanese school red-brick masonry in running bond."""
    br = P["brick"]
    ak = P["aka"]
    kn = P["kinari"]
    st = P["stone"]
    kr = P["kuro"]

    for y in range(y1, y2 + 1):
        row_idx = (y - y1) // 3
        is_h_mortar = ((y - y1) % 3 == 2) and (y < y2)
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == y2:
                c.set(x, y, br[0])
                continue
            rel_x = (x - x1) / max(1.0, float(x2 - x1))
            if is_h_mortar:
                col = (st[2] if sooty else kn[2]) if rel_x < 0.62 else (st[1] if sooty else st[2])
                if x == x1 + 1 and not sooty:
                    col = kn[3]
                c.set(x, y, col)
                continue

            brick_off = 2 if (row_idx % 2 == 1) else 0
            is_v_mortar = ((x - x1 + brick_off) % 4 == 0) and (x > x1 + 1) and (x < x2 - 1)
            if is_v_mortar:
                c.set(x, y, (st[1] if sooty else kn[1]) if rel_x < 0.55 else (kr[2] if sooty else st[1]))
            else:
                b_id = hnoise((x - x1 + brick_off) // 4, row_idx, seed)
                in_top_row = ((y - y1) % 3 == 0)
                if rel_x < 0.32:
                    col = br[5] if (in_top_row and b_id > 360) else (ak[4] if b_id > 660 else br[4])
                elif rel_x < 0.72:
                    col = br[4] if (in_top_row and b_id > 400) else (br[2] if b_id < 200 else br[3])
                else:
                    col = br[3] if (in_top_row and b_id > 640) else br[2]
                if sooty and b_id < 220:
                    col = br[1] if col == br[2] else br[2]
                c.set(x, y, col)


def _draw_organic_foliage_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[RGBA],
    seed: int,
) -> None:
    """
    Paints an asymmetric, jagged 2-4px pixel-clustered foliage sub-lobe
    with top-left sunlit crests and bottom-right deep bough pockets (ZERO smooth spheres).
    tones = [outline_dark, deep_crevice, dark_mid, mid_leaf, lit_leaf, bright_crest]
    """
    c_out, c_crev, c_dmid, c_mid, c_lit, c_hi = tones
    x0 = int(math.floor(cx - rx - 3))
    x1 = int(math.ceil(cx + rx + 3))
    y0 = int(math.floor(cy - ry - 3))
    y1 = int(math.ceil(cy + ry + 3))

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            tuft_3 = 0.14 * math.sin(3.0 * ang + seed * 0.7)
            tuft_5 = 0.11 * math.cos(5.0 * ang - seed * 1.3)
            tuft_7 = 0.09 * math.sin(7.0 * ang + seed * 2.1)
            cell_j = ((hnoise(x // 2, y // 2, seed) % 100) - 50) * 0.0038
            rad_lim = 0.94 + tuft_3 + tuft_5 + tuft_7 + cell_j
            if math.hypot(dx, dy) <= rad_lim:
                mask.add((x, y))

    for (x, y) in mask:
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )

        light = -(0.62 * dx + 0.78 * dy)
        clump = ((hnoise(x // 2, (y + (x // 3)) // 2, seed + 31) % 100) - 48) * 0.0088
        micro = ((hnoise(x, y, seed + 77) % 100) - 50) * 0.0035
        val = light + clump + micro

        if is_edge:
            if dx > 0.22 or dy > 0.30:
                c.set(x, y, c_out if (dx + dy > 0.55) else c_crev)
            elif dx < -0.15 and dy < -0.15:
                c.set(x, y, c_mid if hnoise(x, y, seed + 5) > 380 else c_dmid)
            else:
                c.set(x, y, c_dmid if dy < 0.15 else c_crev)
            continue

        pocket_hole = (hnoise(x // 2, y // 2, seed + 113) < 135) and (val < 0.18)
        if pocket_hole or val < -0.34:
            col = c_crev
        elif val < -0.10:
            col = c_dmid
        elif val < 0.18:
            col = c_mid
        elif val < 0.44:
            col = c_lit
        else:
            col = c_hi
        c.set(x, y, col)


# ==============================================================================
# 1. jp-j08-school-kiosk-bread (64x48, 4x3, Class A)
# Unmanned Japanese high school kobaibu bread kiosk counter window with glass
# display baskets full of yakisoba-pan, melon-pan, curry buns and price board above. NO people.
# ==============================================================================
def gen_school_kiosk_bread() -> None:
    c = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    kn = P["kinari"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    sl = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    ch = P["cha"]
    sw = P["straw"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow shifted slightly down-right
    c.shadow_rect(3, 43, 62, 46, asph[1], pv[1])

    # --- 1. Class A Upper Timber Lintel / Kiosk Canopy Top Plane (x=2..61, y=2..9) ---
    _draw_top_plane(
        c, 2, 2, 61, 9,
        out=wd[0], dk=wd[4], md=cd[4], lt=cd[5], hi=cd[6], eave=wd[1],
        grain=True,
    )

    # Side wooden frame pillars (left x=2..5, right x=58..61, y=10..31)
    for px1, px2 in ((2, 5), (58, 61)):
        c.fill_rect(px1, 10, px2, 31, cd[3] if px1 < 30 else wd[3])
        c.vline(px1, 10, 31, wd[0])
        c.vline(px2, 10, 31, wd[0])
        c.vline(px1 + 1, 10, 31, cd[5] if px1 < 30 else cd[4])
        c.vline(px2 - 1, 10, 31, wd[2])

    # --- 2. Overhead Signboard & Menu Price Strip (x=6..57, y=10..17) ---
    c.fill_rect(6, 10, 57, 17, cr[3])
    c.hline(6, 57, 17, wd[1])

    # Left Kobaibu ("購買部") navy-and-gold school plaque (x=7..19, y=11..16)
    c.fill_rect(7, 11, 19, 16, nv[1])
    c.stroke_rect(7, 11, 19, 16, yl[3])
    # Crisp 3-character pixel kanji strokes ("購 買 部")
    for kx in (9, 13, 17):
        c.hline(kx, kx + 1, 12, wh[6])
        c.vline(kx, 12, 15, wh[6])
        c.set(kx + 1, 14, cr[5])
        c.set(kx + 1, 15, wh[5])

    # Wide Bread Price Menu Board (x=21..56, y=11..16)
    c.fill_rect(21, 11, 56, 16, wh[6])
    c.stroke_rect(21, 11, 56, 16, wd[2])
    # 4 vertical menu cards with colored header tabs & tiny yen price marks
    menu_cols = [
        (23, 29, rd[3], og[4]),   # Yakisoba-pan 150
        (31, 37, gn[3], yl[4]),   # Melon-pan 120
        (39, 45, og[3], ch[4]),   # Curry-pan 130
        (47, 54, bl[3], wh[5]),   # Milk / Anpan 110
    ]
    for mx1, mx2, hcol, dcol in menu_cols:
        c.hline(mx1, mx2, 12, hcol)
        c.set(mx1 + 1, 13, dcol)
        c.set(mx1 + 2, 13, dcol)
        # Tiny price digits on bottom row (y=14..15)
        c.set(mx2 - 2, 14, dw[1])
        c.set(mx2 - 1, 14, rd[3])
        c.set(mx2, 14, dw[1])
        if mx2 < 54:
            c.vline(mx2 + 1, 12, 15, cw[3])

    # Rolled-up aluminum shutter valence above window (x=6..57, y=18..19)
    c.hline(6, 57, 18, sl[5])
    c.hline(6, 57, 19, sl[2])

    # --- 3. Unmanned Kobaibu Window Interior (x=6..57, y=20..26) ---
    # Warm recessed back interior wall & stock shelves (strictly NO people!)
    c.fill_rect(6, 20, 57, 26, dw[2])
    c.hline(6, 57, 20, dw[1])
    # Back storage shelf holding spare folded paper bread bags, milk packs & tea boxes
    c.hline(8, 46, 23, wd[3])
    # Stack of kraft bakery bags (x=9..16, y=21..22)
    c.fill_rect(9, 21, 15, 22, cr[4])
    c.hline(9, 15, 21, cr[5])
    # Spare plastic bakery crate (x=18..27, y=20..22)
    c.fill_rect(18, 20, 27, 22, bl[2])
    c.hline(19, 26, 20, bl[4])
    # Stacked green-tea & juice packs on back shelf (x=30..38, y=20..22)
    c.fill_rect(30, 21, 33, 22, gn[3])
    c.hline(30, 33, 20, wh[5])
    c.fill_rect(35, 21, 38, 22, og[3])
    c.hline(35, 38, 20, wh[5])
    # Unmanned notice sign ("無人販売 / おつり箱") & small wall clock on right back wall (x=48..55)
    c.fill_rect(49, 20, 55, 23, cr[5])
    c.stroke_rect(49, 20, 55, 23, wd[3])
    c.hline(50, 54, 21, rd[3])
    c.hline(50, 53, 22, dw[2])

    # Sliding upper glass sneeze-guard pane & center vertical aluminum mullion
    c.vline(31, 20, 25, sl[4])
    c.vline(32, 20, 25, sl[2])
    # Subtle diagonal glass sheen marks on left & right panes
    for gx, gy in ((10, 21), (11, 20), (13, 22), (14, 21), (41, 21), (42, 20), (44, 22)):
        c.set(gx, gy, gl[5])

    # --- 4. Deep 3/4 Counter Deck & 3 Glass-Front Bread Baskets (x=2..61, y=25..34) ---
    # Counter top slab (8px deep 3/4 top surface y=26..32, bevel y=33, eave y=34)
    _draw_top_plane(
        c, 2, 26, 61, 34,
        out=wd[0], dk=cr[3], md=cr[4], lt=cr[5], hi=cr[6], eave=wd[1],
    )

    # Basket 1 (Left, x=6..20, y=24..31): Yakisoba-pan Basket (焼きそばパン)
    c.fill_rect(6, 25, 20, 31, sw[2])
    c.stroke_rect(6, 25, 20, 31, wd[2])
    c.hline(7, 19, 25, sw[4])
    # 3 plump oblong Yakisoba-pan buns inside basket (golden roll + dark yakisoba noodles + red ginger + green aonori)
    for bx in (8, 12, 16):
        c.fill_rect(bx, 25, bx + 2, 29, cd[5])        # golden koppepan bun sides
        c.set(bx, 25, og[4])
        c.vline(bx + 1, 25, 29, ch[2])                # dark yakisoba noodle filling down center!
        c.set(bx + 1, 27, rd[4])                      # bright red beni-shoga pickled ginger dot!
        c.set(bx + 1, 26, gn[4])                      # green aonori fleck
        c.set(bx + 2, 26, wh[6])                      # clear plastic wrapper highlight glint

    # Basket 2 (Center, x=22..36, y=24..31): Melon-pan Basket (メロンパン)
    c.fill_rect(22, 25, 36, 31, sw[2])
    c.stroke_rect(22, 25, 36, 31, wd[2])
    c.hline(23, 35, 25, sw[4])
    # 2 rows x 3 round golden cross-hatched Melon-pan buns!
    for by in (25, 28):
        for bx in (24, 28, 32):
            c.fill_rect(bx, by, bx + 2, by + 2, yl[4])
            c.set(bx, by, yl[5])                      # sunlit top-left cookie crust
            c.set(bx + 1, by, cr[6])
            c.set(bx + 1, by + 1, cd[4])              # signature diamond lattice score!
            c.set(bx + 2, by + 2, og[3])

    # Basket 3 (Right-Center, x=38..51, y=24..31): Curry-pan Basket (カレーパン)
    c.fill_rect(38, 25, 51, 31, sw[2])
    c.stroke_rect(38, 25, 51, 31, wd[2])
    c.hline(39, 50, 25, sw[4])
    # Plump golden-fried panko curry buns
    for by in (25, 28):
        for bx in (40, 44, 48):
            if bx + 2 <= 50:
                c.fill_rect(bx, by, bx + 2, by + 2, og[3])
                c.set(bx, by, og[4])
                c.set(bx + 1, by, yl[4])              # crispy fried panko crumb sparkle
                c.set(bx + 2, by + 1, ch[4])

    # Glass sneeze-guard front rim & tiny clip-on price tags in front of each basket
    c.hline(6, 51, 24, gl[5])
    for tx in (11, 27, 43):
        c.fill_rect(tx, 31, tx + 3, 32, wh[6])
        c.set(tx + 1, 31, rd[3])
        c.set(tx + 2, 31, dw[1])

    # Unmanned blue coin payment tray & silver call-bell on right end of counter (x=53..59, y=27..31)
    c.fill_rect(53, 28, 57, 31, bl[3])
    c.stroke_rect(53, 28, 57, 31, bl[1])
    c.set(54, 29, bl[5])
    c.set(55, 29, yl[4])                              # 100-yen coin sitting in tray
    # Tiny chrome desk call-bell (x=58..59, y=27..29)
    c.set(58, 27, wh[6])
    c.set(58, 28, sl[5])
    c.set(58, 29, sl[2])

    # --- 5. Lower School Corridor Wooden Wainscot Front Wall (x=2..61, y=35..44) ---
    c.fill_rect(2, 35, 61, 42, cd[3])
    c.vline(2, 35, 44, wd[0])
    c.vline(61, 35, 44, wd[0])
    # Three recessed cream-and-wood corridor cabinet panels
    for px1, px2 in ((5, 21), (23, 40), (42, 58)):
        c.stroke_rect(px1, 36, px2, 41, wd[2])
        c.fill_rect(px1 + 1, 37, px2 - 1, 40, cr[3] if px1 < 42 else cr[2])
        c.hline(px1 + 1, px2 - 1, 37, cr[5])
        c.vline(px1 + 1, 37, 40, cr[4])
    # Dark grey terrazzo/concrete recessed corridor baseboard kickplate (y=42..44)
    c.fill_rect(3, 42, 60, 43, sl[2])
    c.hline(3, 60, 42, wd[1])
    c.hline(2, 61, 44, wd[0])

    c.save("jp-j08-school-kiosk-bread")


# ==============================================================================
# 2. jp-j08-milk-vending-sch (32x48, 2x3, Class A)
# Bright white-and-sky-blue school corridor carton-milk vending machine displaying
# mini white milk, coffee milk and strawberry milk cartons.
# ==============================================================================
def gen_milk_vending_sch() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    sl = P["steel"]
    kr = P["kuro"]
    pk = P["pink"]
    ch = P["cha"]
    cr = P["cream"]
    rd = P["red"]
    gn = P["green"]
    yl = P["yellow"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 43, 29, 46, asph[1], pv[1])

    # --- 1. Class A Top Plane (x=4..27, y=3..9, 7px tall!) ---
    _draw_top_plane(
        c, 4, 3, 27, 9,
        out=nv[1], dk=cw[3], md=cw[4], lt=wh[5], hi=wh[6], eave=bl[2],
    )
    # Sky-blue decorative stripe near front of top lid
    c.hline(5, 26, 7, bl[4])

    # --- 2. Main Vending Cabinet Front Body (x=4..27, y=10..43) ---
    c.fill_rect(4, 10, 27, 43, wh[5])
    c.vline(4, 10, 43, nv[0])
    c.vline(27, 10, 43, nv[0])
    c.vline(5, 10, 42, wh[6])       # sunlit left vertical bevel
    c.vline(26, 10, 42, cw[3])      # shaded right vertical bevel

    # Sky-blue milk marquee header (x=5..26, y=10..13)
    c.fill_rect(5, 10, 26, 13, bl[4])
    c.hline(5, 26, 10, bl[5])
    c.hline(5, 26, 13, bl[2])
    # Cute white milk-carton icon + "MILK" pixel lettering on header
    c.fill_rect(7, 11, 8, 12, wh[6])
    c.set(7, 10, wh[6])
    for lx in (11, 14, 17, 20):
        c.hline(lx, lx + 1, 11, wh[6])
        c.set(lx, 12, gl[6])

    # --- 3. Illuminated Glass Carton Display Window (x=6..20, y=15..29) ---
    c.stroke_rect(6, 15, 20, 29, sl[2])
    c.fill_rect(7, 16, 19, 28, gl[6])
    # Subtle glass highlight
    c.set(8, 16, wh[6])
    c.set(7, 17, wh[6])

    # Row 1 (y=16..19): Mini White School Milk Cartons (white + blue gable-top Tetrapak)
    for mx in (8, 11, 14, 17):
        c.set(mx, 16, bl[4])             # gable roof peak
        c.set(mx + 1, 16, wh[6])
        c.fill_rect(mx, 17, mx + 1, 18, wh[6])
        c.set(mx, 18, bl[4])             # blue milk band
        c.set(mx + 1, 18, bl[5])
    c.hline(7, 19, 19, sl[4])            # shelf rail + tiny selection buttons
    for mx in (8, 11, 14, 17):
        c.set(mx, 19, rd[4])

    # Row 2 (y=20..23): Coffee Milk Cartons (caramel brown + cream gable-top)
    for mx in (8, 11, 14, 17):
        c.set(mx, 20, ch[4])
        c.set(mx + 1, 20, cr[5])
        c.fill_rect(mx, 21, mx + 1, 22, cr[5])
        c.set(mx, 22, ch[3])
        c.set(mx + 1, 22, ch[4])
    c.hline(7, 19, 23, sl[4])
    for mx in (8, 11, 14, 17):
        c.set(mx, 23, rd[4])

    # Row 3 (y=24..27): Strawberry Milk & Yogurt Cartons (pastel pink + green yogurt)
    row3_styles = [
        (8, pk[3], pk[5], wh[6]),
        (11, pk[3], pk[4], pk[5]),
        (14, gn[3], gn[5], wh[6]),
        (17, bl[3], gl[5], wh[6]),
    ]
    for mx, top_c, band_c, body_c in row3_styles:
        c.set(mx, 24, top_c)
        c.set(mx + 1, 24, body_c)
        c.fill_rect(mx, 25, mx + 1, 26, body_c)
        c.set(mx, 26, band_c)
        c.set(mx + 1, 26, top_c)
    c.hline(7, 19, 27, sl[4])
    for mx in (8, 11, 14, 17):
        c.set(mx, 27, yl[4] if mx == 14 else rd[4])
    c.hline(7, 19, 28, sl[3])

    # --- 4. Right Coin & Digital Control Column (x=22..25, y=15..32) ---
    c.fill_rect(22, 15, 25, 31, cw[3])
    c.stroke_rect(22, 15, 25, 31, sl[3])
    # LED digital counter ("100")
    c.fill_rect(23, 17, 24, 18, kr[1])
    c.set(23, 17, gn[4])
    c.set(24, 17, rd[4])
    # Bill slot & coin slot + shiny return lever
    c.hline(23, 24, 20, kr[1])
    c.set(23, 22, sl[6])
    c.set(24, 22, rd[3])
    c.set(24, 24, sl[1])
    # Tiny coin return pocket
    c.fill_rect(23, 28, 24, 29, kr[2])

    # --- 5. Lower Sky-Blue Milk Splash Graphics & Pickup Flap (y=31..42) ---
    # Fresh sky-blue wave band across lower white cabinet
    for x in range(5, 26):
        wy = 31 + ((x // 4) % 2)
        c.vline(x, wy, 34, bl[4] if x < 22 else bl[3])
        c.set(x, wy, gl[5])

    # Recessed dark carton delivery compartment (x=7..20, y=35..40)
    c.stroke_rect(7, 35, 20, 40, sl[2])
    c.fill_rect(8, 36, 19, 39, kr[2])
    c.hline(8, 19, 36, sl[4])       # clear acrylic push-flap top bar
    c.hline(11, 16, 38, gl[4])      # acrylic flap sheen

    # Dark steel plinth & levelling feet (y=42..44)
    c.hline(5, 26, 42, cw[2])
    c.fill_rect(4, 43, 27, 43, nv[0])
    c.fill_rect(6, 44, 9, 44, kr[1])
    c.fill_rect(22, 44, 25, 44, kr[1])

    c.save("jp-j08-milk-vending-sch")


# ==============================================================================
# 3. jp-j08-cafeteria-table-sc (64x32, 4x2, Class B)
# Long laminated cream school cafeteria dining table with bolted stools and two
# plastic trays set with curry-rice, udon bowl and water glasses. NO people.
# ==============================================================================
def gen_cafeteria_table_sc() -> None:
    c = Canvas(64, 32)
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    gl = P["glass"]
    ch = P["cha"]
    og = P["orange"]
    yl = P["yellow"]
    rd = P["red"]
    ak = P["aka"]
    pk = P["pink"]
    gn = P["green"]
    fl = P["foliage"]
    cd = P["cedar"]
    wd = P["wood"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow under table & front/back bolted stools
    c.shadow_rect(5, 21, 59, 29, asph[1], pv[1])
    for sx in (12, 24, 40, 52):
        c.shadow_oval(sx + 0.5, 28.0, 5.2, 2.2, asph[1], pv[1])

    stool_xs = (12, 24, 40, 52)

    # --- 1. Back Row Bolted Round Cafeteria Stools (peeking behind table at y=3..8) ---
    for sx in stool_xs:
        c.fill_ellipse(sx, 5.5, 4.2, 2.2, nv[1])
        c.fill_ellipse(sx, 5.0, 3.6, 1.7, bl[3])
        c.hline(sx - 2, sx + 1, 4, bl[4])
        # Support stem behind table
        c.vline(sx, 7, 9, sl[2])

    # --- 2. Under-Table Tubular Steel Frame & Cantilever Bars (y=17..26) ---
    # Twin vertical end-leg stanchions + central stretcher spine
    for lx in (8, 31, 55):
        c.vline(lx, 17, 25, sl[1])
        c.vline(lx + 1, 17, 25, sl[4])
        c.set(lx, 26, kr[1])
        c.set(lx + 1, 26, kr[2])
    c.hline(9, 55, 21, sl[2])
    c.hline(9, 55, 22, sl[1])

    # --- 3. Long Laminated Cream Cafeteria Tabletop (x=4..59, y=7..17, 11px deep!) ---
    # Crisp 3/4 rectangular top plane framed with grey PVC bumper molding
    for y in range(7, 16):
        for x in range(4, 60):
            if x in (4, 59) or y == 7:
                c.set(x, y, sl[1])
            else:
                col = cr[6] if (x + (y - 7) * 3 < 44) else cr[5]
                c.set(x, y, col)
    c.hline(5, 58, 8, wh[6])
    c.vline(5, 8, 15, wh[6])
    # Grey PVC edge molding bevel (y=16) & under-table shadow (y=17)
    c.set(4, 16, sl[0])
    c.set(59, 16, sl[0])
    c.hline(5, 58, 16, sl[5])
    c.set(4, 17, sl[0])
    c.set(59, 17, sl[0])
    c.hline(5, 58, 17, sl[1])

    # --- 4. Cafeteria Food Trays & Condiments on Tabletop (NO people!) ---
    # Tray 1 (Left, x=11..25, y=9..14): Japanese School Curry-Rice Set!
    c.fill_rect(11, 9, 25, 14, gl[5])
    c.stroke_rect(11, 9, 25, 14, gl[3])
    # Oval white curry plate (x=12..19, y=10..13)
    c.fill_rect(12, 10, 19, 13, wh[6])
    # Left half snowy white rice, right half rich brown curry roux + orange carrot speck!
    c.fill_rect(13, 11, 15, 12, wh[6])
    c.set(14, 11, cr[5])
    c.fill_rect(16, 11, 18, 12, ch[3])
    c.set(17, 11, og[4])                # diced carrot in curry
    c.set(18, 12, ch[2])
    # Mini green salad bowl (x=21..23, y=11..13)
    c.fill_rect(21, 11, 23, 13, wh[5])
    c.set(22, 11, fl[5])
    c.set(21, 12, fl[4])
    c.set(22, 12, rd[4])                # cherry tomato dot
    # Clear water tumbler (x=21..22, y=9..10) & silver spoon (y=14)
    c.fill_rect(22, 9, 23, 10, gl[6])
    c.set(22, 9, wh[6])
    c.hline(14, 18, 14, sl[6])

    # Center table condiment caddy (napkin holder + red-cap shichimi spice jar, x=29..34, y=9..12)
    c.fill_rect(29, 9, 31, 12, sl[4])
    c.fill_rect(29, 9, 31, 10, wh[6])   # white folded napkins peeking up
    c.set(33, 9, rd[3])                 # red shichimi cap
    c.fill_rect(33, 10, 33, 12, wd[2])  # glass/spice bottle

    # Tray 2 (Right, x=38..52, y=9..14): Hot Kitsune/Kamaboko Udon Set!
    c.fill_rect(38, 9, 52, 14, cr[3])
    c.stroke_rect(38, 9, 52, 14, wd[3])
    # Round red-black lacquer udon bowl (x=39..45, y=10..13)
    c.fill_rect(39, 10, 45, 13, ak[1])
    c.fill_rect(40, 10, 44, 12, og[2])  # golden dashi broth
    c.hline(41, 43, 11, wh[6])          # thick white udon noodles!
    c.set(40, 11, og[4])                # golden kitsune aburaage tofu
    c.set(43, 10, pk[4])                # pink-and-white kamaboko fishcake
    c.set(42, 12, gn[4])                # chopped green scallion
    # Side pickled dish / onigiri saucer (x=47..49, y=11..13)
    c.fill_rect(47, 11, 49, 13, wh[6])
    c.set(48, 12, yl[4])                # takuan yellow pickle
    # Water glass (x=48..49, y=9..10) & wooden chopsticks (x=40..45, y=14)
    c.fill_rect(48, 9, 49, 10, gl[6])
    c.set(48, 9, wh[6])
    c.hline(40, 45, 14, cd[5])

    # --- 5. Front Row Bolted Round Blue Stools (y=19..28) ---
    for sx in stool_xs:
        # Curved steel cantilever arm connecting to under-table frame + vertical floor leg
        c.vline(sx, 18, 27, sl[2])
        c.vline(sx + 1, 18, 27, sl[4])
        c.set(sx, 28, kr[1])
        c.set(sx + 1, 28, kr[2])
        # Molded round blue fiberglass stool cap (3/4 ellipse rx=4.3, ry=2.4 at cy=21.5)
        c.fill_ellipse(sx + 0.5, 22.3, 4.4, 2.3, nv[0])      # dark bottom rim
        c.fill_ellipse(sx + 0.5, 21.3, 4.4, 2.3, bl[3])      # mid blue seat body
        c.fill_ellipse(sx + 0.2, 20.9, 3.4, 1.5, bl[4])      # lit top ellipse
        c.hline(sx - 1, sx + 1, 20, bl[5])                   # specular top-left arc
        c.set(sx, 21, bl[2])                                 # center molded dimple

    c.save("jp-j08-cafeteria-table-sc")


# ==============================================================================
# 4. jp-j08-lunch-wagon-metal (48x32, 3x2, Class B)
# Two-tier wheeled stainless steel Japanese kyushoku school lunch delivery wagon
# carrying silver soup can, bread basket and blue crate of milk cartons.
# ==============================================================================
def gen_lunch_wagon_metal() -> None:
    c = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    cd = P["cedar"]
    wd = P["wood"]
    sw = P["straw"]
    og = P["orange"]
    cr = P["cream"]
    gl = P["glass"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(5, 26, 44, 30, asph[1], pv[1])

    # Back swivel wheels (slightly higher & darker for 3/4 depth: x=10..11, 36..37, y=24..27)
    for wx in (10, 36):
        c.fill_rect(wx, 24, wx + 1, 27, kr[1])
        c.set(wx, 24, sl[3])

    # --- 1. Tubular Stainless Push Handles & Corner Uprights ---
    # Left push handle loop (x=3..6, y=7..24) & Right push handle loop (x=41..44, y=7..24)
    c.hline(4, 6, 7, sl[5])
    c.hline(4, 6, 8, sl[2])
    c.vline(3, 8, 14, sl[5])
    c.vline(4, 8, 14, sl[2])
    c.hline(4, 6, 14, sl[3])

    c.hline(41, 43, 7, sl[5])
    c.hline(41, 43, 8, sl[2])
    c.vline(43, 8, 14, sl[4])
    c.vline(44, 8, 14, sl[1])
    c.hline(41, 43, 14, sl[2])

    # Four stainless corner posts (back posts + front posts)
    for px in (6, 40):
        c.vline(px, 8, 25, sl[1])
        c.vline(px + 1, 8, 25, sl[5] if px < 20 else sl[4])

    # --- 2. Lower Stainless Steel Tray Shelf (x=6..41, y=19..25) ---
    _draw_top_plane(
        c, 6, 19, 41, 25,
        out=sl[1], dk=sl[2], md=sl[3], lt=sl[4], hi=sl[5], eave=sl[0],
    )

    # Lower Shelf Left (x=9..21, y=16..22): Stacked White Porcelain Kyushoku Bowls & Ladle
    for stack_x in (10, 16):
        c.fill_rect(stack_x, 18, stack_x + 4, 22, cw[3])
        c.stroke_rect(stack_x, 18, stack_x + 4, 22, cw[1])
        c.hline(stack_x + 1, stack_x + 3, 18, wh[6])
        c.hline(stack_x, stack_x + 4, 20, cw[2])   # nested bowl rim lines
    # Long stainless soup ladle resting diagonally across bowls
    c.hline(12, 21, 17, sl[6])
    c.fill_rect(10, 17, 11, 18, sl[5])

    # Lower Shelf Right (x=24..38, y=16..23): Iconic Blue Slotted Plastic Milk Crate!
    c.fill_rect(24, 17, 38, 23, bl[3])
    c.stroke_rect(24, 17, 38, 23, nv[1])
    # Mini white-and-blue milk cartons packed tightly inside top of crate (y=16..18)
    for mx in range(25, 38, 2):
        c.set(mx, 16, wh[6])
        c.set(mx + 1, 16, bl[4])
        c.set(mx, 17, wh[5])
        c.set(mx + 1, 17, wh[6])
    # Crate front rim & vertical ventilation slots
    c.hline(25, 37, 18, bl[5])
    for sx in (26, 29, 32, 35):
        c.vline(sx, 20, 22, nv[1])
        c.vline(sx + 1, 20, 22, bl[4])

    # Re-assert lower shelf front stainless raised lip (y=23..25) so items sit inside tray!
    c.hline(7, 40, 23, sl[6])
    c.hline(7, 40, 24, sl[4])
    c.hline(6, 41, 25, sl[0])

    # --- 3. Upper Stainless Steel Tray Shelf (x=6..41, y=9..15) ---
    _draw_top_plane(
        c, 6, 9, 41, 15,
        out=sl[1], dk=sl[3], md=sl[4], lt=sl[5], hi=sl[6], eave=sl[1],
    )

    # Upper Shelf Left (x=8..19, y=2..13): Tall Cylindrical Stainless Soup Can (食缶 Shokkan)
    # Cylindrical body (x=9..18, y=5..13) with vertical metallic specular band
    for y in range(5, 14):
        for x in range(9, 19):
            if x in (9, 18):
                c.set(x, y, sl[1])
            elif x in (11, 12):
                c.set(x, y, cw[5])      # bright stainless vertical highlight!
            elif x in (10, 13, 14):
                c.set(x, y, sl[5])
            elif x in (15, 16):
                c.set(x, y, sl[4])
            else:
                c.set(x, y, sl[2])
    # 3/4 Elliptical Stainless Lid Cap (y=2..5 — full >=4px tall ellipse cap!)
    c.fill_ellipse(13.5, 4.0, 4.8, 2.1, sl[1])
    c.fill_ellipse(13.5, 3.8, 4.0, 1.5, sl[5])
    c.hline(11, 15, 3, wh[6])
    # Top central loop handle & side clamp latches
    c.hline(13, 14, 2, sl[6])
    c.set(8, 6, sl[4])
    c.set(8, 7, sl[2])
    c.set(19, 6, sl[4])
    c.set(19, 7, sl[1])

    # Upper Shelf Right (x=22..38, y=4..13): Kyushoku Bread Tray Basket full of Koppepan Rolls!
    c.fill_rect(22, 6, 38, 13, sw[3])
    c.stroke_rect(22, 6, 38, 13, wd[2])
    # Plump golden koppepan bread rolls arranged in 2 rows inside basket (y=4..10)
    for bx in (23, 27, 31, 35):
        if bx + 2 <= 37:
            # Back row roll crest
            c.fill_rect(bx, 4, bx + 2, 6, cd[5])
            c.set(bx, 4, cd[6])
            c.set(bx + 1, 5, og[4])
            # Front row roll
            c.fill_rect(bx, 7, bx + 2, 9, og[4])
            c.set(bx, 7, cr[5])
            c.set(bx + 1, 7, cd[6])
            c.set(bx + 2, 8, cd[4])
    # Clear hygienic vinyl cover sheen over bread basket + woven front basket rim
    c.set(25, 5, wh[6])
    c.set(32, 6, wh[6])
    c.hline(23, 37, 10, sw[5])
    c.hline(23, 37, 11, cd[3])
    for wx in range(24, 37, 2):
        c.set(wx, 11, wd[2])

    # Re-assert upper tray front stainless lip (y=13..15)
    c.hline(7, 40, 13, cw[5])
    c.hline(7, 40, 14, sl[4])
    c.hline(6, 41, 15, sl[1])

    # --- 4. Front Swivel Rubber Casters (x=7..9 and x=38..40, y=26..29) ---
    for wx in (7, 38):
        c.hline(wx, wx + 2, 26, sl[5])      # chrome caster fork
        c.fill_rect(wx, 27, wx + 2, 29, kr[2])
        c.set(wx + 1, 28, sl[4])            # wheel axle rivet
        c.set(wx + 2, 29, kr[0])

    c.save("jp-j08-lunch-wagon-metal")


# ==============================================================================
# 5. jp-j08-drinking-fountain (48x32, 3x2, Class B)
# Outdoor Japanese schoolyard ceramic-tiled concrete drinking fountain basin
# with three chrome upward-arc bubbler spigots and sparkling water stream.
# ==============================================================================
def gen_drinking_fountain() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["tile"]
    gl = P["glass"]
    cn = P["concrete"]
    sl = P["steel"]
    kr = P["kuro"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow & wet concrete pad underneath
    c.shadow_rect(4, 25, 44, 30, asph[1], pv[1])
    c.fill_rect(6, 26, 41, 29, cn[2])
    c.hline(6, 41, 29, cn[0])
    # Dark iron drain grate in concrete apron center (x=21..26, y=27..28)
    c.fill_rect(21, 27, 26, 28, kr[1])
    for gx in (22, 24):
        c.set(gx, 27, sl[3])

    # --- 1. Twin Concrete Support Piers & Central Galvanized Drain Pipe (y=21..28) ---
    for px1, px2 in ((7, 12), (35, 40)):
        c.fill_rect(px1, 21, px2, 28, cn[4])
        c.vline(px1, 21, 28, cn[0])
        c.vline(px2, 21, 28, cn[0])
        c.vline(px1 + 1, 22, 27, cn[5])
        c.vline(px2 - 1, 22, 27, cn[2])
        c.hline(px1 + 1, px2 - 1, 22, cn[1])    # under-trough shadow
    # Central S-trap metal drain pipe (x=23..25, y=22..27)
    c.vline(23, 22, 27, sl[2])
    c.vline(24, 22, 27, sl[5])
    c.vline(25, 22, 27, sl[1])

    # --- 2. Back Ceramic-Tiled Pipe Ledge (x=4..43, y=6..11) ---
    _draw_top_plane(
        c, 4, 6, 43, 11,
        out=tl[0], dk=tl[4], md=tl[5], lt=tl[6], hi=cw[5], eave=tl[1],
    )
    # Mosaic tile joint marks along top ledge
    for tx in range(7, 42, 3):
        c.set(tx, 7, tl[4])
        c.set(tx, 8, tl[3])

    # --- 3. Deep 3/4 Ceramic-Tiled Trough Basin (x=4..43, y=11..21) ---
    # Outer left/right thick tiled sidewalls (x=4..6 and x=41..43)
    c.fill_rect(4, 11, 6, 17, cw[5])
    c.fill_rect(41, 11, 43, 17, tl[5])
    c.vline(4, 11, 21, tl[0])
    c.vline(43, 11, 21, tl[0])

    # Recessed Inner Trough Back Wall (x=7..40, y=11..13) & Deep Shaded Wet Basin Floor (y=14..16)
    for y in range(11, 14):
        for x in range(7, 41):
            is_grid = ((x - 7) % 3 == 0) or (y == 13)
            c.set(x, y, tl[2] if is_grid else tl[3])
    for y in range(14, 17):
        for x in range(7, 41):
            # Deep cool water-filled ceramic trough floor so white water streams & splashes pop!
            col = gl[3] if ((x + y) % 4 != 0) else gl[4]
            if y == 14:
                col = tl[2]
            c.set(x, y, col)
    # Inner trough outline & central round chrome drain strainer (x=23..25, y=15)
    c.vline(6, 11, 16, tl[1])
    c.vline(41, 11, 16, tl[1])
    c.fill_rect(23, 15, 25, 15, sl[4])
    c.set(24, 15, kr[1])

    # Front Tiled Rim Top (y=17..18) & Mosaic Ceramic Front Apron (y=19..21)
    c.hline(5, 42, 17, wh[6])
    for x in range(5, 43):
        is_joint = ((x - 5) % 3 == 0)
        c.set(x, 18, tl[4] if is_joint else cw[5])
        c.set(x, 19, tl[3] if is_joint else (gl[5] if ((x // 3) % 2 == 0) else wh[5]))
        c.set(x, 20, tl[2] if is_joint else (tl[5] if ((x // 3) % 2 == 0) else cw[4]))
    c.hline(4, 43, 21, tl[0])

    # --- 4. Three Chrome Upward-Arc Bubbler Spigots & Sparkling Water Streams! ---
    # Horizontal chrome water supply pipe running along inner trough at y=13
    c.hline(8, 39, 13, sl[5])
    c.hline(8, 39, 14, sl[1])

    for idx, fx in enumerate((12, 23, 34)):
        # Gleaming chrome upward-angled drinking bubbler spigot & side valve wheel
        c.fill_rect(fx - 1, 11, fx + 1, 13, sl[2])
        c.set(fx, 11, sl[6])
        c.set(fx, 10, wh[6])            # shiny chrome nozzle tip
        c.set(fx - 1, 12, cw[5])        # side turn-knob highlight

        if idx in (0, 1):
            # Active upward-curving sparkling water stream rising above the ledge (y=3..14)!
            # Dark water-sheen halo underneath arc on bright ledge so stream reads crisply at 1x!
            c.set(fx + 1, 8, gl[4])
            c.set(fx + 2, 7, gl[4])
            c.set(fx + 3, 8, gl[4])
            c.set(fx + 4, 10, gl[4])
            # Bright sparkling water parabola: nozzle (fx,9) -> apex (fx+2,4) -> basin splash (fx+5,15)
            c.set(fx, 9, wh[6])
            c.set(fx + 1, 6, wh[6])
            c.set(fx + 1, 7, gl[6])
            c.hline(fx + 2, fx + 3, 4, wh[6])   # high sparkling water crest above back ledge!
            c.set(fx + 2, 5, gl[6])
            c.set(fx + 4, 6, wh[6])
            c.set(fx + 4, 7, gl[6])
            c.set(fx + 5, 9, wh[6])
            c.set(fx + 5, 11, gl[6])
            c.set(fx + 5, 13, wh[6])
            # Splash crown ripples in the dark-blue basin water!
            c.set(fx + 4, 15, wh[6])
            c.set(fx + 5, 15, gl[6])
            c.set(fx + 6, 15, wh[6])
            c.set(fx + 3, 2, wh[6])             # tiny sun-sparkle droplet in air!
        else:
            # Third spigot gently bubbling a small sparkling dome
            c.set(fx, 9, wh[6])
            c.set(fx + 1, 9, gl[6])
            c.set(fx + 1, 10, gl[5])

    c.save("jp-j08-drinking-fountain")


# ==============================================================================
# 6. jp-j08-courtyard-bench-tr (48x32, 3x2, Class B)
# Brick courtyard planter wrap-around wooden bench shaded by a small flowering
# shrub and dappled sunlight.
# ==============================================================================
def gen_courtyard_bench_tr() -> None:
    c = Canvas(48, 32)
    br = P["brick"]
    kn = P["kinari"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    so = P["soil"]
    fl = P["foliage"]
    lw = P["lawn"]
    pk = P["pink"]
    wh = P["white"]
    yl = P["yellow"]
    cr = P["cream"]
    kr = P["kuro"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow with soft courtyard footprint
    c.shadow_rect(4, 24, 44, 30, asph[1], pv[1])

    # --- 1. Raised Brick Courtyard Planter Box Core (x=9..38, y=14..26) ---
    # Back & side red-brick coping rim
    c.fill_rect(9, 14, 38, 19, br[4])
    c.stroke_rect(9, 14, 38, 19, br[0])
    for x in range(10, 38):
        c.set(x, 14, kn[3] if (x % 4 == 0) else br[5])
    # Rich dark soil bed & lush green groundcover inside brick rim (x=11..36, y=15..18)
    for y in range(15, 19):
        for x in range(11, 37):
            n = hnoise(x, y, 42)
            if (x < 18 or x > 29) and ((x + y) % 2 == 0 or y == 16):
                c.set(x, y, lw[3] if n > 480 else fl[3])
            else:
                c.set(x, y, so[1] if n < 420 else so[2])
    # Tiny fallen blossom petals on planter greenery
    c.set(14, 16, pk[5])
    c.set(32, 16, pk[4])

    # --- 2. Multi-Stemmed Courtyard Flowering Shrub / Ornamental Tree (y=1..18) ---
    # Graceful gnarled woody trunk + root flare rising from center soil (x=21..26, y=11..18)
    c.fill_rect(22, 11, 25, 17, wd[2])
    c.hline(21, 26, 17, dw[1])
    c.set(22, 17, wd[3])
    c.vline(22, 11, 16, dw[1])
    c.vline(23, 11, 17, cd[4])
    c.vline(25, 11, 16, dw[0])
    # Branch forks reaching into lower canopy
    c.line(22, 13, 17, 9, wd[3])
    c.line(25, 13, 30, 9, dw[2])

    # Lush asymmetric multi-lobed organic leaf crown (6 overlapping clusters, ZERO smooth sphere!)
    leaf_tones = [fl[0], fl[1], fl[2], fl[3], fl[4], fl[5]]
    _draw_organic_foliage_lobe(c, 16.5, 9.2, 6.8, 4.6, leaf_tones, seed=11)
    _draw_organic_foliage_lobe(c, 30.8, 9.4, 6.5, 4.5, leaf_tones, seed=23)
    _draw_organic_foliage_lobe(c, 23.5, 5.8, 8.0, 4.8, leaf_tones, seed=37)
    _draw_organic_foliage_lobe(c, 15.0, 6.5, 5.0, 3.6, leaf_tones, seed=53)
    _draw_organic_foliage_lobe(c, 31.5, 6.8, 4.8, 3.5, leaf_tones, seed=67)
    _draw_organic_foliage_lobe(c, 24.5, 8.8, 6.2, 4.0, leaf_tones, seed=71)

    # Charming courtyard pink & white blossom clusters across sunlit boughs!
    flower_clusters = [
        (13, 6, True), (18, 4, True), (23, 3, True), (20, 7, True),
        (27, 4, True), (32, 6, False), (16, 9, True), (24, 8, True),
        (29, 9, False), (11, 8, True), (34, 9, False),
    ]
    for fx, fy, sunlit in flower_clusters:
        c.set(fx, fy, wh[6] if sunlit else pk[4])
        c.set(fx + 1, fy, pk[5] if sunlit else pk[3])
        c.set(fx, fy + 1, pk[4] if sunlit else pk[2])
        if sunlit and (fx % 2 == 1):
            c.set(fx + 1, fy + 1, yl[5])

    # --- 3. Wrap-Around Slatted Wooden Courtyard Bench (x=4..43, y=15..28) ---
    # Exposed red-brick planter front wall behind/under the wrap-around wooden bench
    _draw_running_brick_face(c, 9, 18, 38, 27, seed=88)
    # Front brick coping rim peeking cleanly between soil bed & front bench backrest lip (y=18)
    for x in range(10, 38):
        c.set(x, 18, kn[2] if (x % 4 == 0) else br[4])

    # Left & Right Side Wing Bench Seats wrapping around the brick planter flanks (y=15..23)
    for wx1, wx2 in ((4, 9), (38, 43)):
        _draw_top_plane(
            c, wx1, 15, wx2, 23,
            out=wd[0], dk=wd[4], md=cd[4], lt=cd[5], hi=cd[6], eave=wd[1],
        )
        # Vertical wooden slat line on side wings
        vx = wx1 + 3 if wx1 < 20 else wx2 - 3
        c.vline(vx, 16, 20, wd[3])
        # Side iron leg bracket under wing bench
        lx = wx1 + 1 if wx1 < 20 else wx2 - 2
        c.fill_rect(lx, 24, lx + 1, 27, kr[1])
        c.set(lx, 24, kr[3])

    # Main Front Wrap-Around Slatted Wooden Bench Seat joining the side wings (x=4..43, y=19..24)
    for y in range(19, 23):
        for x in range(4, 44):
            if x in (4, 43) or (y == 19 and 9 <= x <= 38):
                c.set(x, y, wd[0])
                continue
            # Mitered diagonal corner joints at left (x=5..8) & right (x=39..42)
            if (x - 4 == y - 19) or (43 - x == y - 19):
                c.set(x, y, wd[2])
                continue
            # Horizontal wooden slat gap at y=21
            if y == 21 and (x % 2 == 0):
                c.set(x, y, wd[2])
                continue
            # Dappled tree shadow directly under center crown (x=16..31) vs sunlit bench ends!
            in_shade = (16 <= x <= 31) and not (21 <= x <= 23 and y == 20)
            if in_shade:
                col = wd[4] if ((x + y) % 5 != 0) else cd[4]
            else:
                col = cd[6] if (y == 20 and x < 16) else cd[5]
            c.set(x, y, col)
    # Front wooden edge bevel (y=23) & overhang shadow (y=24)
    c.set(4, 23, wd[0])
    c.set(43, 23, wd[0])
    for x in range(5, 43):
        c.set(x, 23, cd[4] if (17 <= x <= 30) else cr[5])
    c.hline(4, 43, 24, wd[0])
    # Two fallen blossom petals resting on the wooden bench slats
    c.set(11, 20, pk[5])
    c.set(36, 21, pk[4])

    # Three sturdy dark iron bench legs under the front seat (x=9, 23, 37, y=25..28)
    for lx in (9, 23, 37):
        c.vline(lx, 25, 28, kr[2])
        c.vline(lx + 1, 25, 28, kr[0])

    c.save("jp-j08-courtyard-bench-tr")


# ==============================================================================
# 7. jp-j08-rabbit-hutch-sch (48x32, 3x2, Class B)
# Classic Japanese elementary school wooden-and-wire-mesh rabbit hutch coop with
# pitched roof, straw bedding, orange carrots and two cute white & brown bunnies inside.
# ==============================================================================
def gen_rabbit_hutch_sch() -> None:
    c = Canvas(48, 32)
    md = P["midori"]
    gn = P["green"]
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    sw = P["straw"]
    yl = P["yellow"]
    og = P["orange"]
    fl = P["foliage"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    ch = P["cha"]
    bl = P["blue"]
    sl = P["steel"]
    kr = P["kuro"]
    cr = P["cream"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 26, 44, 30, asph[1], pv[1])

    # --- 1. Pitched Painted-Green School Coop Roof in 3/4 (x=3..44, y=2..10, 9px deep!) ---
    # Wooden ridge beam at top (y=2..3)
    c.hline(4, 43, 2, wd[0])
    c.hline(4, 43, 3, cd[5])
    c.set(3, 3, wd[0])
    c.set(44, 3, wd[0])
    # Sloped corrugated forest-green roof plane (y=4..8) with crisp vertical rib seams
    for y in range(4, 9):
        for x in range(3, 45):
            if x in (3, 44):
                c.set(x, y, md[0])
                continue
            rib = ((x - 4) % 4 == 0)
            sunlit = (x + (y - 4) * 2 < 32)
            if rib:
                col = md[2] if sunlit else md[1]
            else:
                col = (md[5] if y <= 5 else md[4]) if sunlit else md[3]
            c.set(x, y, col)
    # Front eave trim highlight (y=9) & deep under-eave shadow (y=10)
    c.set(3, 9, md[0])
    c.set(44, 9, md[0])
    c.hline(4, 43, 9, md[6])
    c.hline(3, 44, 10, dw[0])

    # --- 2. Hutch Timber Frame & Left Wooden Nesting Box (x=5..42, y=11..25) ---
    # Left enclosed wooden sleeping shelter (x=5..16, y=11..25)
    c.fill_rect(5, 11, 16, 25, cd[3])
    c.vline(5, 11, 28, wd[0])
    c.vline(16, 11, 25, wd[1])
    for py in (14, 18, 22):
        c.hline(6, 15, py, wd[2])       # horizontal clapboard plank seams
    c.vline(6, 11, 24, cd[5])
    # Cute elementary-school nameplate ("うさぎ小屋") pinned on left door (x=7..13, y=12..15)
    c.fill_rect(7, 12, 13, 15, cr[6])
    c.stroke_rect(7, 12, 13, 15, wd[2])
    c.set(9, 13, og[4])                 # tiny carrot doodle on sign
    c.set(11, 13, dw[1])
    c.set(12, 13, dw[1])
    # Dark arched pop-hole doorway from shelter into wire run (x=13..15, y=18..23)
    c.fill_rect(13, 18, 15, 23, dw[0])
    c.set(13, 18, wd[2])

    # --- 3. Right Wire-Mesh Run Interior: Straw Bedding, Carrots & 2 Cute Bunnies! (x=17..41, y=11..24) ---
    # Deep cozy shaded hutch interior backdrop (y=11..20)
    c.fill_rect(17, 11, 41, 20, dw[1])
    c.hline(17, 41, 11, dw[0])

    # Golden straw bedding floor (x=17..41, y=21..24)
    for y in range(21, 25):
        for x in range(17, 42):
            n = hnoise(x, y, 77)
            c.set(x, y, sw[4] if n > 620 else (yl[4] if n > 850 else (sw[2] if n < 240 else sw[3])))

    # **Bunny 1 (Left-Center, x=19..25, y=14..22): Fluffy Snowy-White School Bunny!**
    # Twin upright white bunny ears with pastel-pink inner ear!
    c.vline(23, 14, 16, wh[6])
    c.set(23, 15, pk[4])
    c.vline(25, 14, 16, wh[5])
    c.set(25, 15, pk[3])
    # Plump snowy-white body & head facing slightly right toward carrot
    c.fill_rect(19, 18, 23, 22, wh[6])
    c.fill_rect(22, 17, 25, 21, wh[6])
    c.set(18, 20, wh[6])                # fluffy white puff tail!
    c.set(19, 22, cw[3])                # soft belly shadow
    c.set(20, 22, wh[6])                # little white paw
    c.set(23, 22, wh[6])                # front paw
    c.set(24, 18, rd[3])                # cute ruby-pink bunny eye!
    c.set(25, 19, pk[4])                # tiny pink nose

    # Fresh bright-orange carrot with green leafy top right in front of White Bunny (x=25..28, y=21..22)
    c.set(26, 22, og[4])
    c.set(27, 22, og[3])
    c.set(28, 21, fl[5])                # green carrot leaves!
    c.set(28, 22, gn[4])

    # **Bunny 2 (Right-Center, x=32..37, y=15..22): Cute Cinnamon-Brown Loaf Bunny!**
    # Upright cinnamon ears (x=32, 34, y=15..17)
    c.vline(32, 15, 17, ch[5])
    c.set(32, 16, pk[3])
    c.vline(34, 15, 17, ch[4])
    # Round warm brown bunny head & loaf body facing slightly left
    c.fill_rect(32, 18, 34, 21, ch[5])
    c.fill_rect(34, 18, 37, 22, ch[4])
    c.set(35, 18, ch[6])                # sunlit back highlight
    c.set(38, 21, wh[6])                # tiny white cottontail puff!
    c.set(33, 19, dw[0])                # dark bead eye!
    c.set(32, 20, pk[3])                # little nose
    c.hline(33, 36, 22, ch[3])

    # Second carrot & small blue ceramic water dish in right corner (x=38..40, y=22..23)
    c.set(30, 23, og[4])
    c.set(31, 23, og[3])
    c.fill_rect(38, 22, 40, 23, bl[4])
    c.set(39, 22, wh[6])                # water gleam

    # --- 4. Galvanized Wire-Mesh Front Frame & Wooden Hutch Legs (y=11..28) ---
    # Delicate wire-mesh grid drawn ONLY over empty background/straw cells where it won't obscure bunny eyes/faces!
    bunny_keepout = set()
    for bx in range(18, 26):
        for by in range(14, 22):
            bunny_keepout.add((bx, by))
    for bx in range(32, 39):
        for by in range(15, 22):
            bunny_keepout.add((bx, by))

    for y in range(12, 24):
        for x in range(17, 41):
            if x == 29:
                continue
            if (x, y) in bunny_keepout:
                # Very sparse single wire glint on body edge only so bunnies stay crystal clear!
                if (x + y) % 7 == 0 and x not in (24, 33):
                    c.set(x, y, sl[4])
                continue
            if (x % 3 == 0) and (y % 3 == 0):
                c.set(x, y, sl[4])
            elif ((x + y) % 6 == 0) and y < 21:
                c.set(x, y, sl[2])

    # Wooden center mullion stiles, bottom sill & slide-bolt latch
    c.vline(29, 11, 24, cd[4])
    c.set(29, 17, sl[6])                # shiny silver door latch
    c.set(30, 17, sl[5])
    c.vline(42, 11, 28, wd[0])
    c.vline(41, 11, 25, cd[4])
    c.hline(5, 42, 24, cd[4])
    c.hline(5, 42, 25, wd[0])

    # Short sturdy wooden legs lifting hutch off schoolyard soil (y=26..28)
    for lx in (6, 16, 29, 40):
        c.fill_rect(lx, 26, lx + 1, 28, wd[2])
        c.set(lx, 26, cd[4])
        c.set(lx + 1, 28, wd[0])

    c.save("jp-j08-rabbit-hutch-sch")


# ==============================================================================
# 8. jp-j08-incinerator-old-sc (32x48, 2x3, Class A)
# Nostalgic retro Japanese schoolyard brick-and-iron trash incinerator firebox
# with tall cylindrical grey metal chimney pipe and ash hatch.
# ==============================================================================
def gen_incinerator_old_sc() -> None:
    c = Canvas(32, 48)
    br = P["brick"]
    rt = P["rooftile"]
    sl = P["steel"]
    ib = P["ibushi"]
    kr = P["kuro"]
    cn = P["concrete"]
    og = P["orange"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(3, 41, 29, 46, asph[1], pv[1])

    # --- 1. Stepped Concrete Foundation Slab (x=4..27, y=40..44) ---
    c.fill_rect(4, 40, 27, 44, cn[3])
    c.stroke_rect(4, 40, 27, 44, cn[0])
    c.hline(5, 26, 40, cn[5])
    c.hline(5, 26, 43, cn[2])

    # --- 2. Class A Firebox Heavy Cast-Iron / Concrete Top Slab (x=5..26, y=21..27, 7px tall!) ---
    _draw_top_plane(
        c, 5, 21, 26, 27,
        out=kr[0], dk=ib[3], md=ib[4], lt=ib[5], hi=ib[6], eave=kr[1],
    )
    # Hinged angled iron top-feed hatch plate on left side of top plane (x=7..11, y=22..25)
    c.fill_rect(7, 22, 11, 24, kr[3])
    c.stroke_rect(7, 22, 11, 24, kr[1])
    c.set(8, 22, sl[5])                 # iron lift handle

    # --- 3. Tall Cylindrical Galvanized Grey Metal Chimney Flue & Rain Cap (y=2..24) ---
    # Cast-iron elliptical base collar flange seated on firebox top plane (x=12..21, y=22..24)
    c.fill_ellipse(16.5, 23.2, 4.8, 1.8, kr[1])
    c.fill_ellipse(16.5, 22.8, 4.2, 1.4, sl[3])

    # Cylindrical metal chimney pipe (x=13..20, y=6..23, width 8px)
    for y in range(6, 24):
        for x in range(13, 21):
            if x in (13, 20):
                c.set(x, y, kr[0])
            elif x == 15:
                c.set(x, y, sl[6])      # bright cylindrical left-center highlight!
            elif x in (14, 16):
                c.set(x, y, sl[5])
            elif x in (17, 18):
                c.set(x, y, sl[3])
            else:
                c.set(x, y, sl[2])
            # Nostalgic weathered rust patina specks on old chimney pipe
            if (x, y) in ((17, 10), (18, 11), (16, 17), (18, 18)):
                c.set(x, y, rt[3])

    # Riveted iron collar bands & diagonal guy-wire brace strut
    for ry in (12, 18):
        c.hline(13, 20, ry, kr[2])
        c.set(14, ry, sl[5])
        c.set(17, ry, sl[4])
    # Iron brace strut anchoring chimney to right side of firebox top (x=21..24, y=15..22)
    c.line(20, 15, 24, 22, kr[2])
    c.set(24, 22, sl[4])

    # Conical Rain-Cap Arrestor at Chimney Top with >=4px 3/4 Elliptical Cap! (x=11..22, y=2..6)
    # Wire spark-arrestor neck cage at y=6..7
    for sx in (14, 16, 18):
        c.set(sx, 6, kr[1])
    # Conical rain hood (3/4 top ellipse y=2..5)
    c.fill_ellipse(16.5, 4.2, 5.5, 2.2, kr[0])
    c.fill_ellipse(16.5, 3.8, 4.8, 1.7, sl[4])
    c.fill_ellipse(15.8, 3.3, 3.2, 1.1, sl[5])
    c.hline(15, 17, 2, sl[6])

    # --- 4. Soot-Weathered Red-Brick Firebox Front & Cast-Iron Doors (x=5..26, y=28..40) ---
    _draw_running_brick_face(c, 5, 28, 26, 40, seed=108, sooty=True)

    # Bolted dark cast-iron corner reinforcement angle-straps (x=5..6 and x=25..26)
    for cx1 in (5, 25):
        c.vline(cx1, 28, 40, kr[0])
        c.vline(cx1 + (1 if cx1 == 5 else -1), 28, 40, kr[2])
        for by in (30, 34, 38):
            c.set(cx1 + (1 if cx1 == 5 else -1), by, sl[4])

    # Upper Heavy Cast-Iron Feed Hatch Door (x=9..22, y=29..34)
    c.fill_rect(9, 29, 22, 34, kr[2])
    c.stroke_rect(9, 29, 22, 34, kr[0])
    c.hline(10, 21, 30, kr[4])
    # Left iron hinges & right latch handle bar
    c.set(9, 30, sl[4])
    c.set(9, 33, sl[4])
    c.vline(20, 31, 32, sl[5])
    # Subtle warm ember/rust vent slots on iron door
    for vx in (12, 14, 16):
        c.set(vx, 32, og[3] if vx == 14 else kr[0])

    # Lower Ash Cleanout Hatch & Pale Grey Ash Dust (x=10..21, y=36..39)
    c.fill_rect(10, 36, 21, 39, kr[1])
    c.stroke_rect(10, 36, 21, 39, kr[0])
    c.hline(11, 20, 37, kr[3])
    c.set(19, 38, sl[4])
    # Trace of pale grey wood-ash dust on concrete ledge below ash door
    c.hline(12, 18, 40, cn[5])
    c.set(15, 41, cn[4])

    c.save("jp-j08-incinerator-old-sc")


# ==============================================================================
# 9. jp-j08-trash-sorting-sch (48x32, 3x2, Class B)
# Trio of color-coded Japanese school recycling bins (red burnable, blue
# non-burnable, green PET/cans) with crisp icon stickers.
# ==============================================================================
def gen_trash_sorting_sch() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    gn = P["green"]
    fl = P["foliage"]
    gl = P["glass"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow beneath the 3 bins
    c.shadow_rect(2, 25, 46, 30, asph[1], pv[1])

    bins = [
        # (x1, x2, kind, lid_ramp)
        (3, 15, "burn", [rd[0], rd[2], rd[3], rd[4], rd[5]]),
        (17, 29, "nonburn", [nv[0], bl[2], bl[3], bl[4], bl[5]]),
        (31, 43, "petcan", [gn[0], gn[2], gn[3], gn[4], gn[5]]),
    ]

    for x1, x2, kind, lr in bins:
        c_out, c_dk, c_md, c_lt, c_hi = lr

        # --- 1. Molded Color-Coded 3/4 Recycling Hood Lid (y=5..12, 8px tall!) ---
        _draw_top_plane(
            c, x1, 5, x2, 12,
            out=c_out, dk=c_dk, md=c_md, lt=c_lt, hi=c_hi, eave=c_out,
        )

        if kind in ("burn", "nonburn"):
            # Angled dark swing-flap push slot inset into 3/4 lid top (x1+2..x2-2, y=7..10)
            c.fill_rect(x1 + 2, 7, x2 - 2, 9, kr[1])
            c.hline(x1 + 3, x2 - 3, 8, kr[3])       # swing flap bevel
            c.hline(x1 + 2, x2 - 2, 10, c_dk)
        else:
            # Classic twin circular PET-bottle & aluminum-can drop holes!
            for hx in (x1 + 3, x1 + 8):
                c.fill_rect(hx, 7, hx + 2, 9, kr[0])
                c.set(hx, 7, c_lt)
                c.set(hx + 2, 9, c_hi)              # circular hole bottom rim glint

        # --- 2. Clean Off-White School Plastic Lower Bin Body (y=13..27) ---
        for y in range(13, 28):
            for x in range(x1, x2 + 1):
                if x in (x1, x2) or y == 27:
                    c.set(x, y, sl[1])
                elif x == x1 + 1:
                    c.set(x, y, wh[6])
                elif x >= x2 - 2:
                    c.set(x, y, cw[3])
                else:
                    c.set(x, y, wh[5] if y < 25 else cw[4])
        # Colored top collar trim band at y=13
        c.hline(x1 + 1, x2 - 1, 13, c_md)

        # --- 3. Crisp Color-Bordered Icon Sticker Plaque on Front (x1+2..x2-2, y=15..23) ---
        sx1, sx2 = x1 + 2, x2 - 2
        c.fill_rect(sx1, 15, sx2, 23, wh[6])
        c.stroke_rect(sx1, 15, sx2, 23, c_md)
        c.hline(sx1 + 1, sx2 - 1, 16, c_lt)         # colored label header bar

        cx = (sx1 + sx2) // 2
        if kind == "burn":
            # Crisp red/orange pixel FLAME icon ("もえる")
            c.set(cx, 18, rd[4])
            c.hline(cx - 1, cx + 1, 19, rd[3])
            c.set(cx, 19, og[4])
            c.hline(cx - 1, cx + 1, 20, rd[3])
            c.set(cx, 20, yl[5])
            c.hline(cx - 1, cx + 1, 21, rd[2])
            c.set(cx, 21, og[4])
        elif kind == "nonburn":
            # Crisp blue broken-plate / metal-cup non-burnable icon ("もえない")
            c.hline(cx - 1, cx + 1, 18, bl[4])
            c.set(cx - 1, 19, bl[3])
            c.set(cx + 1, 19, bl[3])
            c.set(cx, 20, bl[4])
            c.hline(cx - 1, cx + 1, 21, bl[2])
        else:
            # Crisp green PET bottle + silver can duo icon ("PET・缶")
            # Left: PET bottle silhouette
            c.set(cx - 1, 18, gn[4])
            c.vline(cx - 2, 19, 21, gn[3])
            c.vline(cx - 1, 19, 21, gl[5])
            # Right: mini soda can
            c.fill_rect(cx + 1, 19, cx + 2, 21, sl[4])
            c.set(cx + 1, 19, wh[6])
            c.set(cx + 1, 20, gn[3])

        # Recessed base toe-kick line
        c.hline(x1 + 2, x2 - 2, 26, cw[2])

    c.save("jp-j08-trash-sorting-sch")


# ==============================================================================
# 10. jp-j08-vending-ice-school (32x48, 2x3, Class A)
# Iconic pastel-blue-and-pink Japanese Seventeen Ice cone/bar vending machine
# with illuminated colorful ice-cream selection grid.
# ==============================================================================
def gen_vending_ice_school() -> None:
    c = Canvas(32, 48)
    pk = P["pink"]
    gl = P["glass"]
    bl = P["blue"]
    nv = P["navy"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    cd = P["cedar"]
    ch = P["cha"]
    yl = P["yellow"]
    og = P["orange"]
    tl = P["teal"]
    fl = P["foliage"]
    rd = P["red"]
    sl = P["steel"]
    kr = P["kuro"]
    asph = P["asphalt"]
    pv = P["pavement"]

    # Ground contact shadow
    c.shadow_rect(4, 43, 29, 46, asph[1], pv[1])

    # --- 1. Class A Pastel-Pink & White Top Plane (x=4..27, y=3..9, 7px tall!) ---
    _draw_top_plane(
        c, 4, 3, 27, 9,
        out=pk[1], dk=pk[3], md=pk[4], lt=pk[5], hi=wh[6], eave=pk[2],
    )

    # --- 2. Main Cabinet Body (x=4..27, y=10..43) ---
    c.fill_rect(4, 10, 27, 43, wh[6])
    c.vline(4, 10, 43, nv[1])
    c.vline(27, 10, 43, nv[1])
    c.vline(5, 10, 42, wh[6])
    c.vline(26, 10, 42, gl[4])

    # Iconic Pastel-Pink "17 ICE" Top Marquee Header (x=5..26, y=10..14)
    c.fill_rect(5, 10, 26, 14, pk[4])
    c.hline(5, 26, 10, pk[5])
    c.hline(5, 26, 14, pk[2])
    # Crisp white-and-blue "17" emblem badge on left (x=7..12, y=11..13)
    c.fill_rect(7, 11, 12, 13, wh[6])
    # Digit '1' (x=8) & Digit '7' (x=10..11) in navy/blue!
    c.vline(8, 11, 13, bl[3])
    c.hline(10, 11, 11, bl[3])
    c.vline(11, 11, 13, bl[3])
    # Pastel white-script logo dots + cute mini cone emblem on right (x=14..24)
    c.hline(14, 19, 12, wh[6])
    c.set(15, 11, yl[5])
    c.set(23, 11, wh[6])            # mini scoop
    c.set(23, 12, pk[5])
    c.set(23, 13, cd[5])            # mini waffle cone

    # --- 3. Illuminated 17-Flavor Ice Cream Selection Grid (x=6..20, y=15..29) ---
    c.stroke_rect(6, 15, 20, 29, gl[4])
    c.fill_rect(7, 16, 19, 28, cr[6])

    # 3 Illuminated Rows of Cute Miniature Cones & Ice Bars + Push Buttons!
    # Row 1 (y=16..19): 4 colorful Waffle Cones (Strawberry, Mint-Choc, Vanilla, Chocolate)
    row1_scoops = [(8, pk[4]), (11, tl[5]), (14, wh[6]), (17, ch[3])]
    for ix, scol in row1_scoops:
        c.set(ix, 16, scol)
        c.set(ix + 1, 16, wh[6] if scol != wh[6] else cr[5])
        c.set(ix, 17, cd[5])        # golden waffle cone base
        c.set(ix + 1, 17, cd[4])
        c.set(ix, 18, pk[3])        # pink flavor push-button below cone!
    c.hline(7, 19, 19, gl[5])

    # Row 2 (y=20..23): 4 colorful Ice Bars / Popsicles (Grape, Orange-Mango, Matcha, Cookie-Cream)
    row2_bars = [(8, nv[4]), (11, og[4]), (14, fl[5]), (17, cr[5])]
    for ix, bcol in row2_bars:
        c.fill_rect(ix, 20, ix + 1, 21, bcol)
        c.set(ix, 22, cd[5])        # wooden popsicle stick
        c.set(ix + 1, 22, pk[4])    # button dot
    c.hline(7, 19, 23, gl[5])

    # Row 3 (y=24..27): 4 more Deluxe Cones (Peach-Pink, Soda-Blue, Lemon, Caramel)
    row3_scoops = [(8, pk[5]), (11, gl[5]), (14, yl[4]), (17, og[3])]
    for ix, scol in row3_scoops:
        c.set(ix, 24, scol)
        c.set(ix + 1, 24, scol)
        c.set(ix, 25, cd[5])
        c.set(ix + 1, 25, cd[4])
        c.set(ix, 27, bl[4])        # blue selection button
    c.hline(7, 19, 28, gl[4])

    # --- 4. Right Pastel-Blue Coin & Digital Selection Strip (x=22..25, y=15..30) ---
    c.fill_rect(22, 15, 25, 30, gl[5])
    c.stroke_rect(22, 15, 25, 30, bl[3])
    # Dark LED price window
    c.fill_rect(23, 17, 24, 18, kr[1])
    c.set(23, 17, og[4])
    c.set(24, 17, yl[5])
    # Bill & coin slots + shiny return lever
    c.hline(23, 24, 20, kr[1])
    c.set(23, 22, wh[6])
    c.set(24, 22, pk[4])
    c.fill_rect(23, 27, 24, 28, sl[2])

    # --- 5. Lower Pastel-Blue & Pink Pop Stripes + Insulated Ice Pickup Door (y=31..42) ---
    for y in range(31, 42):
        for x in range(5, 26):
            # Cheerful diagonal pastel sky-blue & pink pop band
            band = (x + y) // 4
            if band % 3 == 0:
                col = gl[6]
            elif band % 3 == 1:
                col = wh[6]
            else:
                col = pk[5]
            if x == 25:
                col = gl[4]
            c.set(x, y, col)

    # Insulated white-framed ice-cream delivery flap door (x=7..20, y=35..40)
    c.stroke_rect(7, 35, 20, 40, bl[3])
    c.fill_rect(8, 36, 19, 39, cw[4])
    c.hline(8, 19, 36, wh[6])       # insulated thick top hinge bar
    c.fill_rect(10, 37, 17, 38, kr[2])
    c.hline(11, 16, 37, sl[5])      # push-in handle lip

    # Base trim & dark steel feet (y=42..44)
    c.hline(5, 26, 42, gl[4])
    c.fill_rect(4, 43, 27, 43, nv[1])
    c.fill_rect(6, 44, 9, 44, kr[1])
    c.fill_rect(22, 44, 25, 44, kr[1])

    c.save("jp-j08-vending-ice-school")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-school-kiosk-bread", 4, 3, "A"),
    ("jp-j08-milk-vending-sch", 2, 3, "A"),
    ("jp-j08-cafeteria-table-sc", 4, 2, "B"),
    ("jp-j08-lunch-wagon-metal", 3, 2, "B"),
    ("jp-j08-drinking-fountain", 3, 2, "B"),
    ("jp-j08-courtyard-bench-tr", 3, 2, "B"),
    ("jp-j08-rabbit-hutch-sch", 3, 2, "B"),
    ("jp-j08-incinerator-old-sc", 2, 3, "A"),
    ("jp-j08-trash-sorting-sch", 3, 2, "B"),
    ("jp-j08-vending-ice-school", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 358
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J08 Japanese School Kobaibu Kiosk, Cafeteria, Drinking Fountain & Rabbit Hutch - Batch j08_b07 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 10 + (266 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j08-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_school_kiosk_bread()
    gen_milk_vending_sch()
    gen_cafeteria_table_sc()
    gen_lunch_wagon_metal()
    gen_drinking_fountain()
    gen_courtyard_bench_tr()
    gen_rabbit_hutch_sch()
    gen_incinerator_old_sc()
    gen_trash_sorting_sch()
    gen_vending_ice_school()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
