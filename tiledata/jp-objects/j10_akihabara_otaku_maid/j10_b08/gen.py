#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe — Batch j10_b08
(지하 아이돌·라이브 굿즈·아키바 거리 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people (strictly unmanned booths, kiosks, carts & street props!)
  - Authentic 3/4 top-down orthographic RPG perspective (Class A/B physical depth rules)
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

    def fill_ring(
        self,
        cx: float,
        cy: float,
        r_out: float,
        r_in: float,
        c: RGBA,
    ) -> None:
        x_min = int(cx - r_out - 1)
        x_max = int(cx + r_out + 1)
        y_min = int(cy - r_out - 1)
        y_max = int(cy + r_out + 1)
        ro2 = r_out * r_out
        ri2 = r_in * r_in
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = x - cx
                dy = y - cy
                d2 = dx * dx + dy * dy
                if ri2 <= d2 <= ro2:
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
    c.set(x1, y2 - 1, out)
    c.set(x2, y2 - 1, out)
    c.hline(x1 + 1, x2 - 1, y2 - 1, hi)
    c.set(x2 - 1, y2 - 1, lt)
    c.set(x1, y2, out)
    c.set(x2, y2, out)
    c.hline(x1 + 1, x2 - 1, y2, eave)


# ==============================================================================
# 1. jp-j10-idol-goods-booth (64x48, 4x3, Class A)
# Unmanned colorful Japanese idol concert merch tent/counter displaying
# glowing penlights, printed T-shirts, muffler towels and CD stacks. NO people.
# ==============================================================================
def gen_idol_goods_booth() -> None:
    c = Canvas(64, 48)
    pk = P["pink"]
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    gr = P["green"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under wide 4-tile pop-up merch booth (x=2..61, y=43..46)
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A Orthographic 3/4 Striped Pop-Up Tent Canopy Top (x=3..60, y=2..10, 9px deep!)
    for y in range(2, 10):
        for x in range(3, 61):
            if x in (3, 60) or y == 2:
                c.set(x, y, pk[0])
            else:
                stripe = ((x - 4) // 6) % 3
                sunlit = (x + (y - 2) * 2) < 46
                if stripe == 0:
                    col = pk[5] if sunlit else pk[4]
                elif stripe == 1:
                    col = wh[6] if sunlit else wh[5]
                else:
                    col = tl[5] if sunlit else tl[4]
                if y == 3 and stripe != 1:
                    col = wh[6] if stripe == 0 else tl[5]
                c.set(x, y, col)
    # 1px crisp front roof fold highlight at y=10
    c.set(3, 10, pk[0])
    c.set(60, 10, pk[0])
    for x in range(4, 60):
        stripe = ((x - 4) // 6) % 3
        c.set(x, 10, wh[6] if stripe == 1 else (pk[5] if stripe == 0 else tl[5]))

    # Scalloped Canopy Valance Banner (x=3..60, y=11..14) with central "IDOL GOODS" star crest
    for x in range(3, 61):
        stripe = ((x - 4) // 6) % 3
        vcol = pk[3] if stripe == 0 else (wh[4] if stripe == 1 else tl[3])
        if x in (3, 60):
            vcol = pk[0]
        c.vline(x, 11, 13, vcol)
        if ((x - 3) % 4) in (1, 2) and x not in (3, 60):
            c.set(x, 14, pk[1])
        else:
            c.set(x, 13, pk[0])

    # Center Header Sign Plaque mounted across valance (x=20..43, y=9..14)
    c.fill_rect(20, 9, 43, 14, nv[1])
    c.stroke_rect(20, 9, 43, 14, pk[4])
    c.hline(21, 42, 10, nv[2])
    # Pixel star + "LIVE" / "GOODS" graphic emblem
    c.fill_rect(22, 11, 24, 12, yl[5])
    c.set(23, 10, wh[6])
    for tx, tcol in ((26, pk[5]), (28, wh[6]), (30, tl[5]), (32, yl[5]), (35, wh[6]), (37, pk[5]), (39, tl[5])):
        c.vline(tx, 11, 12, tcol)
    c.set(41, 11, yl[5])

    # 3. Unmanned Booth Interior Backdrop & Vertical Aluminum Tent Legs (y=14..28)
    c.fill_rect(5, 14, 58, 28, nv[0])
    c.hline(5, 58, 15, ink[0])
    # Left & Right vertical aluminum pop-up tent poles (x=4..5 and x=58..59)
    c.fill_rect(4, 14, 5, 44, st[4])
    c.vline(4, 14, 44, st[1])
    c.vline(5, 14, 28, st[6])
    c.fill_rect(58, 14, 59, 44, st[3])
    c.vline(59, 14, 44, st[1])
    # Rear dark tent leg shadows visible inside corners
    c.vline(7, 15, 27, st[1])
    c.vline(56, 15, 27, st[1])

    # Hanging Horizontal crossbar inside booth (x=7..56, y=16)
    c.hline(7, 56, 16, st[4])

    # --- Hanging Concert T-Shirt #1 (Pink Tour Tee with Star Wing Logo, x=8..18, y=16..26 — NO human!) ---
    c.set(13, 16, st[6])  # wire hanger hook
    c.hline(11, 15, 17, wh[5])  # hanger shoulders
    c.fill_rect(8, 18, 18, 20, pk[4])  # short sleeves
    c.fill_rect(10, 18, 16, 26, pk[4])  # shirt torso
    c.hline(12, 14, 18, pk[2])  # collar scoop
    c.vline(10, 18, 26, pk[5])
    # Star graphic print on T-shirt chest
    c.fill_rect(12, 20, 14, 22, yl[5])
    c.set(13, 21, wh[6])
    c.hline(11, 15, 24, wh[6])

    # --- Hanging Concert T-Shirt #2 (Navy/Cyan Live Tee, x=20..30, y=16..26 — NO human!) ---
    c.set(25, 16, st[6])
    c.hline(23, 27, 17, wh[5])
    c.fill_rect(20, 18, 30, 20, nv[3])
    c.fill_rect(22, 18, 28, 26, nv[2])
    c.hline(24, 26, 18, nv[0])
    # Glowing cyan diamond/heart crest print
    c.fill_rect(24, 20, 26, 22, tl[5])
    c.set(25, 21, wh[6])
    c.hline(23, 27, 24, pk[4])

    # --- Two Hanging Idol Slogan Muffler Towels (x=32..45, y=17..26) ---
    # Top muffler towel (Yellow & Pink bold idol call stripes)
    c.fill_rect(32, 17, 45, 20, yl[4])
    c.stroke_rect(32, 17, 45, 20, rd[2])
    for mx in (34, 36, 39, 41, 43):
        c.vline(mx, 18, 19, pk[3])
    # Lower muffler towel (Cyan & White live slogan towel)
    c.fill_rect(32, 22, 45, 25, tl[4])
    c.stroke_rect(32, 22, 45, 25, bl[2])
    for mx in (34, 37, 39, 42):
        c.vline(mx, 23, 24, wh[6])

    # --- Merch Price List Menu Board on Right Back Wall (x=47..55, y=17..26) ---
    c.fill_rect(47, 17, 55, 26, wh[6])
    c.stroke_rect(47, 17, 55, 26, pk[3])
    c.hline(48, 54, 18, rd[4])  # "PRICE" header bar
    for py, pcol in ((20, pk[3]), (22, bl[3]), (24, tl[3])):
        c.hline(48, 51, py, pcol)
        c.hline(53, 54, py, rd[3])

    # 4. Deep 3/4 Merch Counter Table (x=4..59, y=27..44)
    # 7px 3/4 Pastel-Pink Tablecloth Top Surface (y=27..33)
    _draw_top_plane(c, 4, 27, 59, 33, pk[1], pk[3], pk[4], pk[5], wh[6], pk[1])

    # --- Items Arranged on Countertop (y=23..32) ---
    # (A) Acrylic Rack of 6 Glowing Idol Concert Penlights on Left (x=7..21, y=23..31)
    c.fill_rect(7, 29, 21, 31, cw[3])  # clear acrylic stand base
    c.hline(7, 21, 29, wh[6])
    pen_colors = [pk[5], tl[5], yl[5], gr[5], bl[5], rd[5]]
    for idx, pcol in enumerate(pen_colors):
        px = 8 + idx * 2
        c.vline(px, 24, 28, pcol)  # glowing LED tube
        c.set(px, 24, wh[6])       # bright tip sparkle
        c.vline(px, 29, 30, wh[5]) # white grip handle

    # (B) Folded T-Shirt & Towel Stacks in Center-Left (x=24..33, y=27..31)
    c.fill_rect(24, 28, 28, 31, pk[5])
    c.hline(24, 28, 28, wh[6])
    c.hline(24, 28, 30, pk[3])
    c.fill_rect(29, 28, 33, 31, tl[4])
    c.hline(29, 33, 28, tl[5])
    c.hline(29, 33, 30, bl[3])

    # (C) Neat Stacks of Idol Single CDs & Bromide Photo Packs (x=35..46, y=26..31)
    # Left CD jewel-case stack
    c.fill_rect(35, 26, 40, 31, cw[5])
    c.stroke_rect(35, 26, 40, 31, bl[2])
    c.fill_rect(36, 27, 39, 28, pk[4])
    c.hline(36, 39, 30, cw[3])
    # Right CD + yellow OBI strip stack
    c.fill_rect(41, 27, 46, 31, wh[6])
    c.stroke_rect(41, 27, 46, 31, pk[2])
    c.vline(42, 28, 30, yl[5])
    c.fill_rect(43, 28, 45, 29, tl[4])

    # (D) Unmanned Blue Steel Cash Box & Coin Tray on Right (x=49..56, y=27..31)
    c.fill_rect(49, 27, 56, 31, bl[3])
    c.stroke_rect(49, 27, 56, 31, nv[1])
    c.hline(50, 55, 28, bl[5])
    c.hline(51, 54, 29, st[6])  # chrome latch

    # 5. Draped Front Event Tablecloth Skirt (x=5..58, y=34..43)
    c.fill_rect(5, 34, 58, 43, pk[3])
    c.stroke_rect(5, 34, 58, 43, pk[0])
    # Pleated vertical cloth folds
    for fx in range(9, 56, 6):
        c.vline(fx, 34, 42, pk[2])
        c.vline(fx + 1, 34, 42, pk[4])
    # Crisp white & gold front concert banner sign pinned to skirt (x=17..46, y=35..41)
    c.fill_rect(17, 35, 46, 41, wh[6])
    c.stroke_rect(17, 35, 46, 41, yl[3])
    # Winged star & idol logo graphics on front banner
    c.fill_rect(20, 37, 22, 39, pk[4])
    c.set(21, 38, yl[5])
    for lx, lcol in ((25, nv[2]), (27, pk[4]), (29, nv[2]), (32, tl[4]), (34, pk[4]), (36, yl[4]), (38, tl[4])):
        c.vline(lx, 37, 39, lcol)
    c.fill_rect(41, 37, 43, 39, pk[4])
    c.set(42, 38, yl[5])

    # Tent base footplates at y=44
    c.fill_rect(3, 44, 6, 45, st[2])
    c.fill_rect(57, 44, 60, 45, st[2])

    c.save("jp-j10-idol-goods-booth")


# ==============================================================================
# 2. jp-j10-idol-flower-stand (32x48, 2x3, Class A)
# Extravagant Japanese concert congratulatory floral stand bursting with
# pink and yellow roses, balloons and calligraphy ribbon banner.
# ==============================================================================
def gen_idol_flower_stand() -> None:
    c = Canvas(32, 48)
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    bl = P["blue"]
    fl = P["foliage"]
    gr = P["green"]
    wh = P["white"]
    cr = P["cream"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow oval under wrought-iron tripod stand (cx=15.5, cy=44.5)
    c.shadow_oval(15.5, 44.5, 10.5, 2.5, pv[0], pv[1])

    # 2. Wrought-Iron 3/4 Tripod Legs at Bottom (y=37..45)
    # Rear center/offset leg (higher & darker for 3/4 depth)
    c.vline(16, 37, 42, kr[1])
    c.set(16, 42, kr[0])
    # Front-left & front-right splayed iron legs with scrolled feet (y=38..45)
    c.line(12, 37, 7, 44, kr[2])
    c.line(13, 37, 8, 44, kr[4])
    c.fill_rect(6, 44, 8, 45, kr[0])
    c.line(19, 37, 24, 44, kr[2])
    c.line(18, 37, 23, 44, kr[3])
    c.fill_rect(23, 44, 25, 45, kr[0])
    # Iron ring stabilizer brace
    c.hline(10, 21, 41, kr[2])

    # 3. Satin Ribbon Pedestal Skirt & Giant Waist Bow (x=8..23, y=27..39)
    # Tapered pastel-pink & cream pleated wrapping cloth around lower stand
    for y in range(29, 39):
        half_w = 4 + (y - 29) // 2
        x1 = 15 - half_w
        x2 = 16 + half_w
        for x in range(x1, x2 + 1):
            if x in (x1, x2):
                c.set(x, y, pk[1])
            elif (x - x1) % 3 == 0:
                c.set(x, y, pk[5])
            elif (x - x1) % 3 == 1:
                c.set(x, y, pk[4])
            else:
                c.set(x, y, pk[3])
    c.hline(9, 22, 38, yl[4])  # gold trim hem

    # Big Extravagant Crimson-Pink & Gold Ribbon Bow at Waist (x=8..23, y=26..31)
    c.fill_rect(8, 27, 13, 30, rd[4])
    c.stroke_rect(8, 27, 13, 30, rd[1])
    c.hline(9, 12, 28, rd[5])
    c.fill_rect(18, 27, 23, 30, rd[3])
    c.stroke_rect(18, 27, 23, 30, rd[1])
    c.hline(19, 22, 28, rd[4])
    # Gold center knot
    c.fill_rect(14, 27, 17, 30, yl[4])
    c.stroke_rect(14, 27, 17, 30, yl[2])
    c.set(15, 28, yl[5])

    # Twin Fluttering White Calligraphy Ribbons Hanging Down Front (y=29..37)
    c.fill_rect(12, 30, 14, 37, wh[6])
    c.vline(12, 30, 37, wh[3])
    c.set(13, 32, kr[1])
    c.set(13, 34, kr[1])
    c.set(13, 36, rd[3])
    c.fill_rect(17, 30, 19, 36, wh[5])
    c.vline(19, 30, 36, wh[3])
    c.set(18, 32, kr[1])
    c.set(18, 34, kr[1])

    # 4. Glossy Floating Concert Mylar Balloons Crown (y=2..11)
    # Top-left Pink Heart Balloon (x=4..11, y=3..9)
    c.fill_rect(5, 3, 7, 5, pk[4])
    c.fill_rect(9, 3, 11, 5, pk[4])
    c.fill_rect(4, 4, 11, 7, pk[4])
    c.fill_rect(6, 8, 9, 9, pk[3])
    c.set(6, 4, wh[6])  # specular shine
    c.set(5, 5, pk[5])

    # Top-center Golden Star Balloon (x=13..18, y=2..7)
    c.fill_rect(14, 3, 17, 6, yl[4])
    c.hline(15, 16, 2, yl[5])
    c.hline(13, 18, 4, yl[5])
    c.set(14, 7, yl[3])
    c.set(17, 7, yl[3])
    c.set(15, 3, wh[6])

    # Top-right Pastel Cyan Round Balloon (x=20..27, y=3..9)
    c.fill_ellipse(23.5, 6.0, 3.6, 3.0, tl[4])
    c.fill_ellipse(22.8, 5.2, 2.0, 1.5, tl[5])
    c.set(22, 4, wh[6])

    # 5. Lush 3D Multi-Cluster Rose Bouquet Dome (x=3..28, y=8..27)
    # Outer green eucalyptus & rose leaf sprigs framing the floral crown
    leaf_clusters = [
        (3, 15, fl[3]), (4, 13, fl[4]), (3, 20, fl[2]), (5, 24, fl[3]),
        (27, 13, fl[3]), (28, 16, fl[2]), (27, 21, fl[2]), (25, 24, fl[3]),
        (8, 9, fl[4]), (23, 9, fl[3]), (7, 26, fl[2]), (23, 26, fl[1]),
    ]
    for lx, ly, lcol in leaf_clusters:
        c.fill_rect(lx, ly, lx + 1, ly + 1, lcol)
        c.set(lx, ly, gr[4] if lcol in (fl[3], fl[4]) else fl[3])

    # Main 3/4 floral cushion volume (sunlit top-left, deeper lower-right)
    c.fill_ellipse(15.5, 17.5, 11.5, 9.2, pk[2])
    c.fill_ellipse(14.8, 16.2, 10.2, 7.8, pk[3])
    c.fill_ellipse(13.5, 13.5, 8.5, 5.0, pk[4])  # 3/4 sunlit top plane of flower dome!

    # Individual Clustered Pixel Roses (3x3 swirls with bright center & dark petal cup)
    roses = [
        # Top sunlit crown row (y=9..12) -> bright yellow, cream, pastel pink
        (9, 9, yl[5], yl[3], wh[6]),
        (13, 8, pk[5], pk[3], wh[6]),
        (17, 8, yl[5], or_[3], wh[6]),
        (21, 10, pk[4], pk[2], pk[5]),
        # Upper left & right flanks (y=13..18)
        (5, 13, pk[5], pk[3], wh[6]),
        (6, 17, yl[5], yl[3], wh[6]),
        (4, 20, rd[4], rd[2], pk[5]),
        (24, 13, yl[4], or_[3], yl[5]),
        (25, 17, pk[4], pk[2], pk[5]),
        (24, 21, rd[3], rd[1], rd[4]),
        # Lower front lush garland around plaque (y=21..25)
        (8, 22, pk[5], pk[2], wh[6]),
        (12, 23, yl[5], or_[3], wh[6]),
        (16, 23, rd[4], rd[2], pk[5]),
        (20, 22, pk[4], pk[2], yl[5]),
        (10, 25, yl[4], yl[2], yl[5]),
        (19, 25, pk[3], pk[1], pk[5]),
    ]
    for rx, ry, hi_c, sh_c, core_c in roses:
        c.fill_rect(rx, ry, rx + 2, ry + 2, sh_c)
        c.hline(rx, rx + 1, ry, hi_c)
        c.set(rx, ry + 1, hi_c)
        c.set(rx + 1, ry + 1, core_c)

    # 6. Iconic Congratulatory Wooden/Gold Nameboard ("祝 LIVE", x=9..22, y=13..20)
    c.fill_rect(9, 13, 22, 20, cr[6])
    c.stroke_rect(9, 13, 22, 20, yl[3])
    c.hline(10, 21, 13, yl[5])  # top gold frame highlight
    # Red "祝" celebratory stamp on left + dark calligraphy strokes on right
    c.fill_rect(11, 15, 13, 18, rd[3])
    c.set(12, 16, wh[6])
    for cx_pos in (15, 17, 19, 20):
        c.vline(cx_pos, 15, 18, wd[1])
    c.hline(15, 20, 18, pk[4])

    c.save("jp-j10-idol-flower-stand")


# ==============================================================================
# 3. jp-j10-idol-poster-kiosk (48x48, 3x3, Class A)
# Tall illuminated Akihabara street glass billboard kiosk showcasing
# vibrant anime/idol concert posters with bright LED trim.
# ==============================================================================
def gen_idol_poster_kiosk() -> None:
    c = Canvas(48, 48)
    kr = P["kuro"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under street billboard kiosk (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Dark-Steel Kiosk Canopy Roof (x=3..44, y=2..9, 8px deep!)
    _draw_top_plane(c, 3, 2, 44, 9, kr[0], kr[1], kr[2], kr[3], st[4], kr[0])
    # Slim rooftop solar/LED power module inset on roof top plane (x=14..33, y=4..6)
    c.fill_rect(14, 4, 33, 6, nv[1])
    c.stroke_rect(14, 4, 33, 6, kr[0])
    c.hline(15, 32, 4, bl[3])
    # Bright LED under-canopy accent strip at y=10
    for lx in range(5, 43):
        c.set(lx, 10, tl[5] if (lx // 4) % 2 == 0 else pk[5])

    # 3. Main Dark-Steel Double-Glass Lightbox Frame (x=4..43, y=11..38)
    c.fill_rect(4, 11, 43, 38, kr[1])
    c.stroke_rect(4, 11, 43, 38, kr[0])
    c.vline(5, 11, 37, kr[3])
    c.vline(42, 11, 37, kr[2])
    # Center vertical mullion divider (x=23..24)
    c.fill_rect(23, 11, 24, 38, kr[2])
    c.vline(23, 12, 37, st[4])

    # Outer vertical glowing neon-cyan & magenta LED trim strips inside frame
    c.vline(6, 12, 36, tl[5])
    c.vline(41, 12, 36, pk[5])

    # --- LEFT ILLUMINATED POSTER BAY (x=7..22, y=12..36): "AKIBA IDOL FES" Stage Poster ---
    # Deep starry stage background (strictly graphic emblem art — ZERO living people!)
    c.fill_rect(7, 12, 22, 36, nv[1])
    c.stroke_rect(7, 12, 22, 36, gl[4])
    # Top neon-pink festival title header (y=13..16)
    c.fill_rect(8, 13, 21, 16, pk[4])
    c.hline(8, 21, 13, pk[5])
    for hx in (9, 11, 13, 16, 18, 20):
        c.vline(hx, 14, 15, wh[6])
    # Diagonal concert laser beams
    c.line(8, 29, 14, 18, tl[4])
    c.line(21, 29, 15, 18, pk[4])
    # Central Winged Star Microphone Crest Emblem (x=10..19, y=19..28)
    c.fill_rect(13, 20, 16, 23, yl[5])  # glowing gold star core
    c.set(14, 19, wh[6])
    c.set(15, 19, wh[6])
    c.hline(12, 17, 21, wh[6])
    # Stylized white angel wings flanking star
    c.fill_rect(9, 21, 11, 23, wh[6])
    c.set(10, 24, cw[4])
    c.fill_rect(18, 21, 20, 23, wh[5])
    c.set(19, 24, cw[4])
    # Silver microphone stem below emblem
    c.fill_rect(14, 24, 15, 28, st[5])
    c.hline(11, 18, 29, pk[5])
    # Crowd glowstick sea dots along bottom of poster (pure light dots, NO people!)
    for gx in range(8, 22):
        gcol = pk[5] if gx % 3 == 0 else (tl[5] if gx % 3 == 1 else yl[5])
        c.set(gx, 31, gcol)
        c.set(gx, 32, pk[3] if gx % 2 == 0 else bl[3])
    # Gold event date & ticket QR footer bar (y=33..35)
    c.fill_rect(8, 33, 21, 35, yl[4])
    c.hline(9, 16, 34, rd[3])
    c.fill_rect(18, 33, 20, 35, wh[6])
    c.set(19, 34, kr[0])

    # --- RIGHT ILLUMINATED POSTER BAY (x=25..40, y=12..36): "CYBER ANIME EXPO" Poster ---
    c.fill_rect(25, 12, 40, 36, bl[1])
    c.stroke_rect(25, 12, 40, 36, gl[4])
    # Sky gradient top
    c.fill_rect(26, 13, 39, 18, bl[3])
    c.fill_rect(26, 13, 39, 15, tl[4])
    # Bold yellow/red anime title logo block (y=14..17)
    c.fill_rect(27, 14, 38, 17, rd[3])
    c.hline(27, 38, 14, yl[5])
    for hx in (28, 30, 33, 35, 37):
        c.set(hx, 16, wh[6])
    # Stylized Mecha V-Fin Crest & Glowing Energy Crystal Sword (x=28..37, y=19..30, NO person!)
    c.line(27, 20, 32, 23, yl[5])  # golden mecha V-crest left
    c.line(38, 20, 33, 23, yl[5])  # golden mecha V-crest right
    c.fill_rect(31, 22, 34, 28, wh[6])  # crystal blade
    c.vline(32, 19, 30, tl[5])
    c.vline(33, 19, 30, wh[6])
    c.hline(29, 36, 25, pk[4])  # energy crossguard
    # Subtle glass diagonal reflection streak across right glass pane
    c.line(26, 29, 32, 23, gl[6])
    # White & cyan release date banner at bottom (y=32..35)
    c.fill_rect(26, 32, 39, 35, wh[6])
    c.hline(27, 34, 33, nv[2])
    c.hline(27, 38, 34, pk[4])

    # 4. Heavy 3/4 Steel & Concrete Street Plinth Base (x=4..43, y=39..44)
    c.hline(4, 43, 39, st[4])  # 3/4 top plinth bevel ledge
    c.fill_rect(4, 40, 43, 44, kr[2])
    c.stroke_rect(4, 40, 43, 44, kr[0])
    # Ventilation louvers & digital clock/station badge on plinth
    for vx in range(8, 20, 3):
        c.hline(vx, vx + 1, 42, ink[0])
    c.fill_rect(28, 41, 39, 42, nv[1])
    c.hline(30, 37, 41, tl[5])

    c.save("jp-j10-idol-poster-kiosk")


# ==============================================================================
# 4. jp-j10-akiba-street-flag (32x48, 2x3, Class A)
# Tall dark-steel Akiba Chuo-dori streetlight pole flying colorful twin
# vertical anime festival street banners.
# ==============================================================================
def gen_akiba_street_flag() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    st = P["steel"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    wh = P["white"]
    pv = P["pavement"]

    # 1. Ground contact shadow oval under streetlamp base (cx=15.5, cy=44.5)
    c.shadow_oval(15.5, 44.5, 8.5, 2.5, pv[0], pv[1])

    # 2. Heavy Fluted Dark-Steel Chuo-dori Pedestal Base (x=11..20, y=35..45)
    # Bolted octagonal ground plate (x=10..21, y=43..45)
    c.fill_rect(10, 43, 21, 45, kr[1])
    c.hline(11, 20, 43, kr[3])
    c.hline(10, 21, 45, kr[0])
    c.set(11, 44, st[4])
    c.set(20, 44, st[4])

    # Fluted lower column (x=12..19, y=36..42) with 3/4 elliptical top collar (y=35..37)
    c.fill_rect(12, 36, 19, 42, kr[2])
    c.vline(12, 36, 42, kr[0])
    c.vline(13, 36, 42, kr[4])  # sunlit left flute
    c.vline(15, 36, 42, kr[3])
    c.vline(17, 36, 42, kr[1])
    c.vline(19, 36, 42, kr[0])
    # 3/4 elliptical cap ring at y=35..36
    c.hline(12, 19, 35, kr[4])
    c.hline(13, 18, 36, st[4])

    # 3. Central Dark-Steel Cylindrical Pole (x=14..17, y=5..35)
    c.vline(14, 5, 34, kr[0])
    c.vline(15, 5, 34, kr[4])  # cylindrical left highlight
    c.vline(16, 5, 34, kr[2])
    c.vline(17, 5, 34, kr[0])

    # 4. Twin Arched Modern Akiba Chuo-dori LED Streetlamp Heads (x=3..28, y=2..8)
    # Central top pole finial cap (x=13..18, y=2..4)
    c.fill_rect(13, 2, 18, 4, kr[3])
    c.hline(14, 17, 2, st[5])
    # Left & Right sweeping steel luminaire arms
    c.hline(4, 13, 3, kr[3])
    c.hline(4, 13, 4, kr[1])
    c.hline(18, 27, 3, kr[3])
    c.hline(18, 27, 4, kr[1])
    # Left LED fixture housing (3/4 top housing + glowing warm/cool white LED underside)
    c.fill_rect(3, 3, 10, 5, kr[3])
    c.hline(4, 9, 3, st[5])
    c.hline(4, 9, 6, wh[6])  # glowing LED lens
    c.hline(5, 8, 7, tl[5])
    # Right LED fixture housing
    c.fill_rect(21, 3, 28, 5, kr[2])
    c.hline(22, 27, 3, st[4])
    c.hline(22, 27, 6, wh[6])
    c.hline(23, 26, 7, tl[5])

    # 5. Twin Horizontal Banner Bracket Rods (y=11 and y=33)
    c.hline(4, 27, 11, st[4])
    c.set(4, 11, yl[5])   # brass rod end finial
    c.set(27, 11, yl[5])
    c.hline(4, 27, 33, st[3])
    c.set(4, 33, yl[4])
    c.set(27, 33, yl[4])

    # --- LEFT VERTICAL BANNER (x=5..12, y=12..32): Akiba Red & Gold Festival Flag ---
    c.fill_rect(5, 12, 12, 32, rd[3])
    c.vline(5, 12, 32, wh[6])  # crisp white outer trim stripe
    c.vline(6, 12, 32, rd[4])
    c.vline(12, 12, 32, rd[1])
    # Yellow header block + golden star emblem + vertical Japanese pixel lettering ticks
    c.fill_rect(6, 12, 11, 15, yl[4])
    c.hline(6, 11, 12, yl[5])
    c.set(8, 13, rd[3])
    c.set(9, 14, rd[3])
    # Vertical white/gold festival characters down center (x=8..9, y=17..26)
    for fy in (17, 19, 21, 24, 26):
        c.hline(8, 9, fy, wh[6])
        c.set(10, fy + 1, yl[5])
    # Bottom gold diagonal ribbon accent
    c.hline(6, 11, 29, yl[5])
    c.hline(6, 11, 31, wh[6])

    # --- RIGHT VERTICAL BANNER (x=19..26, y=12..32): Electric Cyan/Blue & Pink Anime Flag ---
    c.fill_rect(19, 12, 26, 32, bl[3])
    c.vline(26, 12, 32, wh[5])  # crisp white outer trim stripe
    c.vline(19, 12, 32, bl[1])
    # Top pink diagonal header block
    c.fill_rect(20, 12, 25, 16, pk[4])
    c.hline(20, 25, 12, pk[5])
    c.fill_rect(22, 13, 23, 15, wh[6])
    # Glowing cyan star/wing graphic in middle (y=18..25, NO human!)
    c.fill_rect(21, 19, 24, 22, tl[5])
    c.set(22, 20, wh[6])
    c.set(23, 20, wh[6])
    c.hline(20, 25, 24, yl[5])
    # Lower navy & cyan stripe footer
    c.fill_rect(20, 27, 25, 31, nv[2])
    c.hline(21, 24, 28, tl[5])
    c.hline(21, 24, 30, pk[5])

    c.save("jp-j10-akiba-street-flag")


# ==============================================================================
# 5. jp-j10-akiba-vending-otk (48x48, 3x3, Class A)
# Iconic Akihabara quirky vending machine bank selling hot canned oden,
# rare sodas and mystery boxed collectibles with glowing display.
# ==============================================================================
def gen_akiba_vending_otk() -> None:
    c = Canvas(48, 48)
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    gr = P["green"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under twin Akihabara vending machine bank (x=2..45, y=43..46)
    c.shadow_rect(2, 43, 45, 46, pv[0], pv[1])

    # ==========================================================================
    # LEFT MACHINE (x=3..23, y=3..44): Famous Akihabara Hot Canned Oden Machine
    # ==========================================================================
    # Textbook Class A 3/4 Top Plane (x=3..23, y=3..10, 8px deep!)
    _draw_top_plane(c, 3, 3, 23, 10, rd[0], rd[2], rd[3], rd[4], rd[5], rd[0])

    # Front Cabinet Body (x=3..23, y=11..43)
    c.fill_rect(3, 11, 23, 43, rd[3])
    c.stroke_rect(3, 11, 23, 43, rd[0])
    c.vline(4, 11, 42, rd[4])  # left front corner highlight

    # Top Yellow/Red "おでん缶 (Canned Oden)" Header Banner (x=5..21, y=11..14)
    c.fill_rect(5, 11, 21, 14, yl[4])
    c.hline(5, 21, 11, yl[5])
    # Tiny pixel oden skewer icon (triangle konnyaku + round chikuwa) & red kanji strokes
    c.set(7, 12, cr[5])
    c.set(8, 13, or_[4])
    for kx in (11, 13, 15, 18, 20):
        c.vline(kx, 12, 13, rd[2])

    # Glowing Warm Backlit Product Showcase Window (x=5..21, y=15..28)
    c.fill_rect(5, 15, 21, 28, cr[6])
    c.stroke_rect(5, 15, 21, 28, kr[1])
    # Row 1 (y=16..20): Golden & Red Hot Oden Cans + Orange "HOT" rail
    for cx_pos, ccol in ((6, yl[4]), (9, rd[4]), (12, or_[4]), (15, yl[4]), (18, cr[4])):
        c.fill_rect(cx_pos, 16, cx_pos + 1, 19, ccol)
        c.set(cx_pos, 16, st[6])  # silver can lid
        c.set(cx_pos, 18, rd[2])
    c.hline(6, 20, 20, rd[4])     # warm red "あったか〜い" HOT price rail!
    for bx in range(7, 20, 3):
        c.set(bx, 21, yl[5])      # glowing selection button LEDs

    # Row 2 (y=22..27): Dashi Broth Bottles & Deluxe Oden Cans
    for cx_pos, ccol in ((6, or_[4]), (9, yl[4]), (12, rd[4]), (15, gr[4]), (18, or_[3])):
        c.fill_rect(cx_pos, 23, cx_pos + 1, 26, ccol)
        c.set(cx_pos, 23, st[6])
    c.hline(6, 20, 27, rd[4])

    # Coin/Bill Payment Panel (x=5..21, y=30..34)
    c.fill_rect(13, 30, 21, 34, kr[1])
    c.fill_rect(14, 31, 17, 32, ink[0])
    c.hline(15, 16, 31, rd[4])  # glowing red "150" price LED
    c.set(19, 31, st[5])        # coin slot
    c.hline(18, 20, 33, gr[5])  # glowing green bill slot
    # Cute hot-oden POP sticker on left front (x=6..11, y=30..34)
    c.fill_rect(6, 30, 11, 34, yl[5])
    c.stroke_rect(6, 30, 11, 34, rd[3])
    c.fill_rect(8, 31, 9, 33, or_[4])

    # Recessed Can Pickup Dispenser Flap (x=6..20, y=36..41)
    c.fill_rect(6, 36, 20, 41, kr[0])
    c.fill_rect(7, 37, 19, 40, kr[2])
    c.hline(7, 19, 37, st[4])

    # ==========================================================================
    # RIGHT MACHINE (x=24..44, y=3..44): Mystery Otaku Collectibles & Rare Sodas
    # ==========================================================================
    # Textbook Class A 3/4 Top Plane (x=24..44, y=3..10, 8px deep!)
    _draw_top_plane(c, 24, 3, 44, 10, nv[1], cw[2], cw[4], cw[5], wh[6], nv[1])

    # Front Cabinet Body (x=24..44, y=11..43)
    c.fill_rect(24, 11, 44, 43, wh[5])
    c.stroke_rect(24, 11, 44, 43, nv[1])
    c.vline(25, 11, 42, wh[6])
    c.vline(43, 11, 42, bl[3])

    # Neon Cyan/Pink "MYSTERY BOX" Header Sign (x=26..42, y=11..14)
    c.fill_rect(26, 11, 42, 14, nv[2])
    c.hline(26, 42, 11, tl[5])
    for hx, hcol in ((28, pk[5]), (30, yl[5]), (33, wh[6]), (35, tl[5]), (38, pk[5]), (40, yl[5])):
        c.vline(hx, 12, 13, hcol)

    # Cool-Lit Glass Showcase Window (x=26..42, y=15..29)
    c.fill_rect(26, 15, 42, 29, cw[5])
    c.stroke_rect(26, 15, 42, 29, nv[2])
    # Top Tier (y=16..21): Colorful Mystery Blind-Boxes ("?" collectible boxes!)
    boxes = [(27, pk[4], yl[5]), (31, yl[4], rd[3]), (35, tl[4], wh[6]), (39, bl[4], yl[5])]
    for bx, bcol, qcol in boxes:
        c.fill_rect(bx, 16, bx + 2, 20, bcol)
        c.hline(bx, bx + 2, 16, wh[6])
        c.set(bx + 1, 18, qcol)  # "?" mystery emblem dot
    c.hline(27, 41, 21, bl[4])

    # Bottom Tier (y=23..28): Rare Melon Cream Sodas, Ramune & Energy Cans
    for sx, scol in ((27, gr[5]), (30, tl[5]), (33, pk[4]), (36, bl[4]), (39, yl[5])):
        c.fill_rect(sx, 23, sx + 1, 26, scol)
        c.set(sx, 23, wh[6])
    c.hline(27, 41, 27, tl[4])  # cool blue "つめたい" COLD rail!
    for bx in range(28, 42, 3):
        c.set(bx, 28, tl[5])

    # IC Card Reader & Digital Keypad Panel (x=26..42, y=30..34)
    c.fill_rect(33, 30, 42, 34, nv[1])
    c.fill_rect(34, 31, 36, 33, yl[4])  # yellow Suica/IC tap pad
    c.set(35, 32, tl[5])
    c.fill_rect(38, 31, 41, 33, kr[2])
    c.set(39, 31, tl[5])
    # Pink "NEW!" burst decal on left (x=26..31, y=30..34)
    c.fill_rect(26, 30, 31, 34, pk[4])
    c.hline(27, 30, 32, wh[6])

    # Wide Mystery-Box Dispenser Chute (x=27..41, y=36..41)
    c.fill_rect(27, 36, 41, 41, nv[0])
    c.fill_rect(28, 37, 40, 40, cw[3])
    c.hline(28, 40, 37, wh[6])

    # Heavy rubber leveling feet under both machines at y=44
    for fx in (4, 21, 25, 42):
        c.fill_rect(fx, 44, fx + 1, 44, kr[0])

    c.save("jp-j10-akiba-vending-otk")


# ==============================================================================
# 6. jp-j10-akiba-kebab-cart (64x48, 4x3, Class A)
# Unmanned vibrant red-and-yellow Akihabara sidewalk doner-kebab kiosk with
# rotating vertical meat spit, menu photos and sauce bottles. NO people.
# ==============================================================================
def gen_akiba_kebab_cart() -> None:
    c = Canvas(64, 48)
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    ch = P["cha"]
    rt = P["rooftile"]
    wh = P["white"]
    cr = P["cream"]
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    fl = P["foliage"]
    pv = P["pavement"]
    ink = P["ink"]

    # 1. Ground contact shadow under 4-tile sidewalk kebab kiosk (x=2..61, y=43..46)
    c.shadow_rect(2, 43, 61, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Red-and-Yellow Striped Kiosk Roof (x=3..60, y=3..10, 8px deep!)
    for y in range(3, 9):
        for x in range(3, 61):
            if x in (3, 60) or y == 3:
                c.set(x, y, rd[0])
            else:
                stripe = ((x - 4) // 5) % 2
                sunlit = (x + (y - 3) * 3) < 46
                if stripe == 0:
                    col = rd[4] if sunlit else rd[3]
                else:
                    col = yl[5] if sunlit else yl[4]
                if y == 4:
                    col = rd[5] if stripe == 0 else wh[6]
                c.set(x, y, col)
    # 1px crisp front awning bevel at y=9 + 1px shadow at y=10
    c.set(3, 9, rd[0])
    c.set(60, 9, rd[0])
    for x in range(4, 60):
        stripe = ((x - 4) // 5) % 2
        c.set(x, 9, rd[5] if stripe == 0 else yl[5])
    c.hline(3, 60, 10, rd[0])

    # Stainless Exhaust Vent Hood Chimney on Roof Top Left-Center (x=15..23, y=1..6)
    c.fill_rect(15, 2, 23, 6, st[4])
    c.stroke_rect(15, 2, 23, 6, st[1])
    c.hline(16, 22, 1, st[5])  # 3/4 elliptical vent cap
    c.hline(16, 22, 2, st[6])
    c.vline(16, 2, 5, st[6])

    # Bold Backlit Akiba "STAR KEBAB" Yellow-and-Red Fascia Signboard (x=4..59, y=11..15)
    c.fill_rect(4, 11, 59, 15, yl[4])
    c.stroke_rect(4, 11, 59, 15, rd[1])
    c.hline(5, 58, 11, yl[5])
    # Red star crests + bold pixel "KEBAB" block strokes
    c.fill_rect(7, 12, 10, 14, rd[3])
    c.set(8, 13, wh[6])
    for lx in (15, 17, 20, 22, 25, 27, 30, 32, 35, 37, 41, 43, 45):
        c.vline(lx, 12, 14, rd[2])
    # Appetizing photo badge on right end of header (x=49..56, y=12..14)
    c.fill_rect(49, 12, 56, 14, rd[3])
    c.hline(51, 54, 13, yl[5])

    # 3. Unmanned Open Stainless Kitchen Bay & Menu Pillar (x=4..59, y=16..27)
    c.fill_rect(5, 16, 44, 27, st[2])  # stainless steel back wall
    c.hline(5, 44, 16, st[0])
    # Left crimson frame pillar (x=4..6)
    c.fill_rect(4, 16, 6, 27, rd[3])
    c.vline(4, 16, 27, rd[0])
    c.vline(5, 16, 27, rd[4])

    # --- Iconic Vertical Rotating Doner Kebab Meat Spit Broiler (x=12..25, y=16..27) ---
    # Stainless broiler housing box + glowing orange infrared burner strips at back
    c.fill_rect(12, 16, 25, 27, kr[1])
    c.stroke_rect(12, 16, 25, 27, st[4])
    c.vline(14, 17, 25, or_[4])  # glowing infrared heater left
    c.vline(23, 17, 25, or_[4])  # glowing infrared heater right
    c.vline(18, 16, 26, st[6])   # vertical chrome spit skewer rod
    # Thick roasted tapered golden-brown doner meat cylinder (x=15..22, y=17..25)
    for my in range(17, 26):
        inset = 1 if my >= 23 else 0
        mx1 = 15 + inset
        mx2 = 22 - inset
        for mx in range(mx1, mx2 + 1):
            if mx == mx1:
                mcol = or_[4] if my % 2 == 0 else ch[6]
            elif mx <= 18:
                mcol = ch[5] if (mx + my) % 2 == 0 else rt[4]
            elif mx <= 20:
                mcol = ch[4]
            else:
                mcol = ch[2]
            c.set(mx, my, mcol)
    c.hline(15, 22, 17, or_[5])  # 3/4 top seared meat crown highlight
    c.hline(13, 24, 26, st[5])   # stainless grease drip pan

    # --- Prep Backsplash: Hanging Utensils, Pita Warmers & Lettuce/Tomato Tray (x=27..43, y=17..27) ---
    c.hline(28, 42, 18, st[5])  # utensil hanging rail
    c.vline(30, 18, 22, st[6])  # long kebab slicing knife (hanging safely, unmanned!)
    c.vline(34, 18, 21, st[5])  # stainless tongs
    c.vline(38, 18, 21, st[5])
    # Warm pita bread stack & fresh shredded cabbage/tomato prep GN pans at y=24..27
    c.fill_rect(28, 24, 33, 26, cr[5])
    c.hline(28, 33, 24, cr[6])
    c.fill_rect(35, 24, 38, 26, gr[5])  # shredded lettuce pan
    c.fill_rect(39, 24, 42, 26, rd[4])  # diced tomato pan

    # --- Right Menu Photo Pillar ("MILD / HOT / MIX ¥600", x=45..59, y=16..27) ---
    c.fill_rect(45, 16, 59, 27, rd[3])
    c.vline(59, 16, 27, rd[0])
    # 4 colorful illustrated kebab wrap & rice box photo cards (2x2 grid)
    cards = [(47, 17, yl[5], or_[4]), (53, 17, wh[6], rd[4]), (47, 22, yl[4], gr[4]), (53, 22, wh[6], or_[3])]
    for cx_p, cy_p, bg_c, fg_c in cards:
        c.fill_rect(cx_p, cy_p, cx_p + 4, cy_p + 3, bg_c)
        c.fill_rect(cx_p + 1, cy_p + 1, cx_p + 3, cy_p + 2, fg_c)

    # 4. Deep 3/4 Stainless Serving Counter & Sauce Bottles (x=3..60, y=27..33)
    _draw_top_plane(c, 3, 27, 60, 32, st[1], st[3], st[4], st[5], st[6], st[1])

    # Iconic Row of 4 Kebab Squeeze Sauce Bottles on Counter Left-Center (x=7..18, y=24..30)
    sauces = [(7, rd[4], rd[5]), (10, wh[6], cr[5]), (13, yl[4], yl[5]), (16, or_[4], yl[5])]
    for sx, bcol, ncol in sauces:
        c.fill_rect(sx, 26, sx + 1, 30, bcol)
        c.set(sx, 25, ncol)  # pointed squeeze nozzle

    # Sample Kebab Wrap in Paper Cone Stand + Napkin Box + Tip/Menu Stand (x=23..44, y=25..30)
    # Paper cone kebab sample holder
    c.fill_rect(24, 27, 27, 30, wh[6])
    c.hline(24, 27, 26, cr[5])  # pita top
    c.set(25, 25, gr[5])        # lettuce
    c.set(26, 25, or_[4])       # meat & sauce
    # Napkin dispenser & toothpick jar
    c.fill_rect(31, 27, 35, 30, st[5])
    c.hline(32, 34, 26, wh[6])
    # Yellow "SPICY LEVEL 1-5" mini counter card
    c.fill_rect(39, 26, 44, 30, yl[5])
    c.stroke_rect(39, 26, 44, 30, rd[3])
    c.hline(40, 43, 28, rd[4])

    # 5. Vibrant Red-and-Yellow Front Kiosk Skirt & Caster Wheels (x=4..59, y=33..45)
    c.fill_rect(4, 33, 59, 42, rd[3])
    c.stroke_rect(4, 33, 59, 42, rd[0])
    c.vline(5, 34, 41, rd[4])
    # Bold yellow central promotional panel with kebab emblem & price "¥600"
    c.fill_rect(12, 34, 51, 41, yl[4])
    c.stroke_rect(12, 34, 51, 41, rd[2])
    c.hline(13, 50, 35, yl[5])
    # Appetizing pita-wrap icon on left of panel (x=15..22, y=36..39)
    c.fill_rect(15, 36, 21, 39, cr[5])
    c.hline(16, 20, 36, gr[5])
    c.hline(16, 20, 37, or_[4])
    c.hline(17, 19, 38, rd[4])
    # Bold crimson "KEBAB ¥600" typography bars (x=25..48, y=36..39)
    for tx in (25, 27, 30, 32, 35, 37, 41, 44, 47):
        c.vline(tx, 36, 39, rd[3])
    c.hline(41, 48, 36, rd[4])

    # 4 Heavy-Duty Lockable Kiosk Caster Wheels at y=43..45
    for wx in (7, 21, 41, 54):
        c.fill_rect(wx, 43, wx + 2, 45, kr[1])
        c.set(wx + 1, 43, st[5])
        c.hline(wx, wx + 2, 45, kr[0])

    c.save("jp-j10-akiba-kebab-cart")


# ==============================================================================
# 7. jp-j10-akiba-ped-sign (32x32, 2x2, Class B)
# Red-and-white Japanese Pedestrian Paradise folding road barrier stand
# with blue directional sign.
# ==============================================================================
def gen_akiba_ped_sign() -> None:
    c = Canvas(32, 32)
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under A-frame barrier legs (x=3..28, y=27..30)
    c.shadow_rect(3, 27, 28, 30, pv[0], pv[1])

    # 2. Rear A-Frame Folding Support Legs & Yellow Sandbag Weights (3/4 depth offset!)
    # Rear legs end higher at y=26 and use darker steel/red tones
    c.fill_rect(7, 21, 8, 26, st[2])
    c.fill_rect(23, 21, 24, 26, st[2])
    # Horizontal spreader bars connecting front & rear A-frame legs (y=25)
    c.hline(5, 8, 25, st[3])
    c.hline(23, 26, 25, st[3])
    # Yellow ballast sandbags resting across side spreader bars!
    c.fill_rect(6, 24, 9, 26, yl[3])
    c.hline(6, 8, 24, yl[4])
    c.fill_rect(22, 24, 25, 26, yl[3])
    c.hline(22, 24, 24, yl[4])

    # 3. Front A-Frame Tubular Legs (x=4..6 and x=25..27, y=21..29)
    c.fill_rect(4, 21, 6, 28, rd[3])
    c.vline(4, 21, 28, rd[0])
    c.vline(5, 21, 28, rd[4])
    c.fill_rect(4, 28, 6, 29, kr[1])  # rubber foot cap
    c.fill_rect(25, 21, 27, 28, rd[3])
    c.vline(25, 21, 28, rd[4])
    c.vline(27, 21, 28, rd[0])
    c.fill_rect(25, 28, 27, 29, kr[1])

    # Lower secondary reflective crossbar between front legs (x=6..25, y=23..24)
    c.hline(6, 25, 23, wh[5])
    c.hline(6, 25, 24, st[2])
    for sx in range(7, 25, 4):
        c.hline(sx, sx + 1, 23, rd[3])

    # 4. Wide Red-and-White Reflective Chevron Barrier Beam (x=3..28, y=13..21)
    # 3/4 Top Plane of Molded Barrier Beam (y=13..15, 3px top + 1px bevel highlight)
    for y in range(13, 16):
        for x in range(3, 29):
            if x in (3, 28) or y == 13:
                c.set(x, y, rd[0])
            else:
                band = ((x - 4) // 3) % 2
                c.set(x, y, rd[4] if band == 0 else wh[6])
    # Front Vertical Face with Diagonal Red/White Hazard Stripes (y=16..21)
    for y in range(16, 22):
        for x in range(3, 29):
            if x in (3, 28) or y == 21:
                c.set(x, y, rd[0])
            else:
                band = ((x - 4 + (y - 16)) // 3) % 2
                if band == 0:
                    col = rd[4] if y == 16 else rd[3]
                else:
                    col = wh[6] if y == 16 else wh[5]
                c.set(x, y, col)

    # Amber LED solar flasher lamps mounted on top-left & top-right corners of beam!
    c.fill_rect(5, 11, 6, 13, yl[5])
    c.set(5, 11, wh[6])
    c.fill_rect(25, 11, 26, 13, yl[5])
    c.set(25, 11, wh[6])

    # 5. Center Mounted Circular Blue Japanese Directional Road Sign & Hokoten Plaque (y=2..16)
    # Steel sign mast clasp at center
    c.fill_rect(15, 11, 16, 15, st[4])

    # Circular Blue Japanese Traffic Sign (cx=15.5, cy=7.0, r=5.2)
    # 1px dark steel rear backing rim for crisp Class B 3/4 thin-plate depth
    c.fill_ellipse(15.5, 7.0, 5.6, 5.2, nv[0])
    c.fill_ellipse(15.5, 7.0, 4.9, 4.5, wh[6])   # crisp white reflective outer border
    c.fill_ellipse(15.5, 7.0, 3.8, 3.5, bl[3])   # vivid traffic-sign blue face
    c.set(13, 4, bl[5])
    # Crisp white directional pedestrian/arrow symbol inside blue circle
    c.vline(15, 5, 9, wh[6])
    c.vline(16, 5, 9, wh[6])
    c.hline(13, 18, 7, wh[6])
    c.set(14, 6, wh[6])
    c.set(17, 6, wh[6])

    # Rectangular White/Red "歩行者天国 (Pedestrian Paradise)" Sub-Plaque (x=10..21, y=12..15)
    c.fill_rect(10, 12, 21, 15, wh[6])
    c.stroke_rect(10, 12, 21, 15, rd[3])
    for px_pos in (12, 14, 16, 18, 19):
        c.set(px_pos, 13, nv[1])
        c.set(px_pos, 14, rd[3] if px_pos in (12, 19) else nv[1])

    c.save("jp-j10-akiba-ped-sign")


# ==============================================================================
# 8. jp-j10-akiba-ticket-shop (48x48, 3x3, Class A)
# Compact Akiba discount ticket & live-event voucher kiosk covered in
# colorful yellow and red price strips.
# ==============================================================================
def gen_akiba_ticket_shop() -> None:
    c = Canvas(48, 48)
    yl = P["yellow"]
    rd = P["red"]
    or_ = P["orange"]
    wh = P["white"]
    cw = P["coolwhite"]
    bl = P["blue"]
    nv = P["navy"]
    tl = P["teal"]
    pk = P["pink"]
    gr = P["green"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under compact Akiba ticket booth (x=3..44, y=43..46)
    c.shadow_rect(3, 43, 44, 46, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Weatherproof Booth Roof (x=3..44, y=2..9, 8px deep!)
    _draw_top_plane(c, 3, 2, 44, 9, rd[0], rd[2], rd[3], rd[4], rd[5], rd[0])

    # Bold Bright-Yellow & Crimson Akiba Kinken-Shop Crown Sign ("格安 TICKET", x=4..43, y=10..14)
    c.fill_rect(4, 10, 43, 14, yl[4])
    c.stroke_rect(4, 10, 43, 14, rd[1])
    c.hline(5, 42, 10, yl[5])
    # Red "格安" burst box on left + bold dark-navy/crimson "TICKET" strokes across center
    c.fill_rect(6, 11, 12, 13, rd[3])
    c.set(8, 12, wh[6])
    c.set(10, 12, yl[5])
    for tx in (15, 17, 20, 22, 25, 27, 30, 32, 35, 38, 40):
        c.vline(tx, 11, 13, nv[1] if tx < 34 else rd[3])

    # 3. Main Ticket Kiosk Body (x=4..43, y=15..43)
    c.fill_rect(4, 15, 43, 43, cw[5])
    c.stroke_rect(4, 15, 43, 43, kr[1])

    # --- LEFT & RIGHT WALLS PLASTERED IN ICONIC YELLOW/RED PRICE POP STRIPS ---
    # Left POP Strip Wall (x=5..14, y=15..41)
    c.fill_rect(5, 15, 14, 41, rd[3])
    pop_left = [
        (6, 16, yl[5], rd[3]),
        (6, 20, wh[6], rd[4]),
        (6, 24, yl[4], nv[2]),
        (6, 28, pk[5], rd[3]),
        (6, 32, yl[5], rd[3]),
        (6, 36, tl[5], nv[2]),
    ]
    for px_p, py_p, bg_c, fg_c in pop_left:
        c.fill_rect(px_p, py_p, px_p + 7, py_p + 2, bg_c)
        c.hline(px_p + 1, px_p + 3, py_p + 1, fg_c)
        c.hline(px_p + 5, px_p + 6, py_p + 1, rd[3])

    # Right POP Strip Wall (x=33..42, y=15..41)
    c.fill_rect(33, 15, 42, 41, rd[3])
    pop_right = [
        (34, 16, wh[6], rd[3]),
        (34, 20, yl[5], nv[2]),
        (34, 24, pk[5], rd[3]),
        (34, 28, yl[4], rd[3]),
        (34, 32, wh[6], bl[3]),
        (34, 36, yl[5], rd[4]),
    ]
    for px_p, py_p, bg_c, fg_c in pop_right:
        c.fill_rect(px_p, py_p, px_p + 7, py_p + 2, bg_c)
        c.hline(px_p + 1, px_p + 4, py_p + 1, fg_c)
        c.set(px_p + 6, py_p + 1, rd[3])

    # --- CENTER RECESSED AUTOMATED TICKET VENDING MACHINE (x=15..32, y=15..42) ---
    c.fill_rect(15, 15, 32, 42, st[2])
    c.stroke_rect(15, 15, 32, 42, kr[0])
    c.vline(16, 16, 41, st[4])

    # Top Glowing Live-Event Schedule & Touch Monitor (x=17..30, y=16..21)
    c.fill_rect(17, 16, 30, 21, nv[1])
    c.stroke_rect(17, 16, 30, 21, bl[4])
    c.hline(18, 29, 17, tl[5])
    c.fill_rect(18, 18, 22, 20, pk[4])  # live concert voucher icon
    c.set(20, 19, wh[6])
    c.fill_rect(24, 18, 29, 20, yl[5])  # Shinkansen/event discount badge
    c.hline(25, 28, 19, rd[3])

    # Dense 4x3 Grid of Illuminated Voucher Selection Buttons (x=17..30, y=23..31)
    btn_colors = [yl[5], wh[6], pk[5], tl[5], wh[6], yl[5], tl[5], pk[5], yl[5], wh[6], gr[5], yl[5]]
    for idx, bcol in enumerate(btn_colors):
        bx = 17 + (idx % 4) * 3 + (1 if (idx % 4) >= 2 else 0)
        by = 23 + (idx // 4) * 3
        c.fill_rect(bx, by, bx + 2, by + 1, bcol)
        c.set(bx + 1, by, rd[3] if idx % 3 == 0 else bl[3])

    # Bill Acceptor, Coin Slot & Glowing LED Indicators (x=17..30, y=33..36)
    c.fill_rect(17, 33, 30, 36, kr[1])
    c.hline(18, 22, 34, gr[5])  # glowing green bill slot
    c.set(25, 34, st[6])        # 100/500-yen coin slot
    c.fill_rect(27, 34, 29, 35, rd[4])  # digital price readout

    # Lower Ticket & Change Dispenser Tray + Steel Base Kickplate (y=38..43)
    c.fill_rect(18, 38, 29, 40, kr[0])
    c.hline(19, 28, 39, wh[6])  # dispensed white ticket edge peeking out!
    c.fill_rect(4, 42, 43, 43, kr[2])
    c.hline(4, 43, 43, kr[0])
    # Bright yellow step mat strip in front of machine (x=15..32, y=44)
    c.hline(15, 32, 44, yl[4])
    c.hline(16, 31, 44, rd[3])

    c.save("jp-j10-akiba-ticket-shop")


# ==============================================================================
# 9. jp-j10-itasha-bicycle (48x32, 3x2, Class B)
# Parked sleek Japanese road bicycle with vibrant anime-art solid rear disc
# wheel and colorful decals.
# ==============================================================================
def gen_itasha_bicycle() -> None:
    c = Canvas(48, 32)
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]

    # 1. Ground contact shadow under both road wheels & display stand (x=4..43, y=26..29)
    c.shadow_oval(13.0, 27.5, 8.5, 2.0, pv[0], pv[1])
    c.shadow_oval(35.0, 27.5, 8.5, 2.0, pv[0], pv[1])
    c.shadow_rect(14, 27, 34, 29, pv[1])

    # Rear-hub compact black steel L-stand (x=7..16, y=19..28) keeping bike upright
    c.line(9, 28, 12, 19, kr[2])
    c.hline(7, 15, 28, kr[1])

    # 2. Rear Wheel (cx=13.0, cy=19.0, r=7.8): Iconic Solid Anime-Art Aero Disc Wheel!
    # Dark carbon tire tread
    c.fill_ellipse(13.0, 19.0, 8.0, 8.0, kr[0])
    c.fill_ring(13.0, 19.0, 7.2, 6.2, kr[2])
    # Solid Aero Disc Surface (r <= 6.2) painted in vibrant pastel-pink, cyan & gold star livery!
    c.fill_ellipse(13.0, 19.0, 6.2, 6.2, pk[4])
    # Diagonal sky-blue / cyan ribbon slash across disc wheel (NO human face!)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            if dx * dx + dy * dy <= 36:
                px_x, px_y = 13 + dx, 19 + dy
                if dx + dy < -2:
                    c.set(px_x, px_y, pk[5])
                elif -1 <= dx - dy <= 2:
                    c.set(px_x, px_y, tl[5])
                elif dx + dy > 4:
                    c.set(px_x, px_y, nv[2])
    # Golden winged star magical crest emblazoned on rear disc + silver cassette hub
    c.fill_rect(10, 17, 12, 19, yl[5])
    c.set(11, 16, wh[6])
    c.fill_rect(15, 19, 17, 20, wh[6])
    c.fill_rect(12, 18, 14, 20, st[5])  # rear axle cassette hub
    c.set(13, 19, kr[1])

    # 3. Front Wheel (cx=35.0, cy=19.0, r=7.8): Deep-Section Cyan/Pink Aero Rim & Spokes
    # Subtle fine silver spokes drawn first inside open wheel
    c.line(35, 13, 35, 25, st[4])
    c.line(29, 19, 41, 19, st[4])
    c.line(31, 15, 39, 23, st[3])
    c.line(31, 23, 39, 15, st[3])
    # Carbon tire + deep-section cyan/magenta aero rim ring
    c.fill_ring(35.0, 19.0, 8.0, 6.7, kr[0])
    c.fill_ring(35.0, 19.0, 6.7, 5.1, tl[4])
    c.set(35, 13, pk[5])  # pink rim decal top
    c.set(35, 25, pk[5])  # pink rim decal bottom
    c.set(30, 19, wh[6])  # white aero rim logo left
    c.set(40, 19, wh[6])  # white aero rim logo right
    # Front hub
    c.fill_rect(34, 18, 36, 20, st[5])

    # 4. Sleek Aero Carbon Road Frame with Itasha Livery Decals (x=13..35, y=8..21)
    # Rear chainstay (hub 13,19 -> bottom bracket 22,21) & seatstay (13,19 -> 18,11)
    c.line(13, 19, 22, 21, wh[6])
    c.line(13, 20, 22, 22, pk[3])
    c.line(13, 18, 18, 11, pk[4])

    # Aero Seat Tube (bottom bracket 22,21 -> top cluster 18,10)
    c.line(22, 21, 18, 10, wh[6])
    c.line(21, 21, 17, 10, pk[4])

    # Thick Aero Down Tube wrapped in Pink/Cyan/Yellow Itasha Stripes (22,21 -> head tube 32,11)
    c.line(22, 21, 32, 11, pk[4])
    c.line(23, 21, 33, 11, wh[6])
    c.line(23, 20, 32, 12, tl[5])
    c.set(27, 16, yl[5])  # star decal on down tube
    c.set(28, 15, pk[5])

    # Horizontal Sloping Aero Top Tube (18,10 -> 32,10) — 2px thick showing 3/4 top highlight!
    c.hline(18, 32, 10, wh[6])  # sunlit 3/4 top edge of aero top tube
    c.hline(18, 32, 11, pk[4])  # side decal face
    c.hline(23, 27, 11, tl[5])

    # Aero Carbon Front Fork Blades (head tube 32,10 -> front hub 35,19)
    # Rear fork blade offset 1px left/darker for genuine 3/4 fork depth
    c.line(31, 11, 34, 18, bl[3])
    c.line(32, 11, 35, 19, wh[6])
    c.line(33, 11, 35, 18, pk[4])

    # Pastel Pink Water Bottle in Cage on Down Tube (x=24..26, y=15..18)
    c.fill_rect(24, 15, 26, 17, pk[5])
    c.set(26, 15, tl[5])  # cyan bottle cap

    # Crankset Chainring, Pedals & Chain (cx=22, cy=21)
    c.hline(14, 22, 22, st[3])  # lower chain run
    c.fill_rect(21, 20, 23, 22, kr[2])
    c.set(22, 21, st[5])
    c.line(22, 21, 24, 24, kr[1])
    c.hline(23, 25, 24, pk[4])  # pink anodized flat/clipless pedal

    # 5. Contoured 3/4 Racing Saddle & Drop Handlebars
    # Carbon seatpost + 3/4 narrow racing saddle (x=14..20, y=6..9)
    c.line(18, 10, 17, 8, kr[2])
    c.hline(14, 20, 6, pk[5])   # sunlit top plane of saddle
    c.hline(14, 20, 7, kr[2])   # saddle side skirt
    c.set(15, 6, wh[6])

    # Stem + Dual Drop Handlebars with Pink Bar Tape (3/4 offset: far drop at y=6..9, near drop at y=7..12)
    c.line(32, 10, 33, 7, kr[3])  # stem
    # Far drop bar & brake hood (higher & slightly darker)
    c.hline(33, 37, 6, pk[3])
    c.set(38, 5, kr[2])           # far STI brake lever hood
    # Near drop bar curved hook wrapped in vivid pink bar tape
    c.hline(33, 38, 7, pk[5])
    c.set(39, 6, kr[3])           # near STI brake lever hood
    c.vline(39, 7, 10, pk[4])
    c.hline(36, 38, 11, pk[4])
    # Tiny glowing cycling GPS computer on out-front mount (x=35..36, y=5)
    c.set(35, 5, tl[5])

    c.save("jp-j10-itasha-bicycle")


# ==============================================================================
# 10. jp-j10-akiba-neon-totem (32x64, 2x4, Class A)
# Iconic tall stacked vertical Akihabara neon building pylon bursting with
# red, yellow, cyan and pink shop signs.
# ==============================================================================
def gen_akiba_neon_totem() -> None:
    c = Canvas(32, 64)
    kr = P["kuro"]
    st = P["steel"]
    cn = P["concrete"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    tl = P["teal"]
    bl = P["blue"]
    nv = P["navy"]
    pk = P["pink"]
    gr = P["green"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]

    # 1. Ground contact shadow under tall neon pylon foundation (x=3..28, y=59..62)
    c.shadow_rect(3, 59, 28, 62, pv[0], pv[1])

    # 2. Textbook Class A 3/4 Dark-Steel Pylon Cap Roof (x=5..26, y=2..8, 7px deep!)
    _draw_top_plane(c, 5, 2, 26, 8, kr[0], kr[1], kr[2], kr[3], st[4], kr[0])
    # Twin gooseneck LED down-spotlights protruding from top cap front (x=9..11 and x=20..22)
    c.fill_rect(9, 7, 11, 9, st[4])
    c.set(10, 9, wh[6])
    c.fill_rect(20, 7, 22, 9, st[4])
    c.set(21, 9, wh[6])

    # 3. Main Dark-Steel Structural Pylon Spine & Side Neon Bracket Conduits (y=9..54)
    c.fill_rect(6, 9, 25, 54, kr[1])
    c.vline(6, 9, 54, kr[0])
    c.vline(25, 9, 54, kr[0])

    # Side steel truss brackets & glowing vertical neon edge tubes (x=4..5 and x=26..27)
    for by, lcol, rcol in (
        (11, pk[5], pk[4]),
        (20, yl[5], rd[4]),
        (29, tl[5], bl[4]),
        (38, gr[5], tl[4]),
        (47, or_[5], rd[4]),
    ):
        c.hline(4, 5, by, st[3])
        c.hline(4, 5, by + 5, st[2])
        c.vline(4, by + 1, by + 4, lcol)
        c.hline(26, 27, by, st[2])
        c.hline(26, 27, by + 5, st[1])
        c.vline(27, by + 1, by + 4, rcol)

    # --- TIER 5F (y=10..17): Pastel-Pink & Navy Maid / Idol Cafe Lightbox ---
    c.hline(7, 24, 10, pk[5])  # 3/4 top lightbox rim highlight
    c.fill_rect(7, 11, 24, 17, nv[1])
    c.stroke_rect(7, 11, 24, 17, pk[4])
    # "5F" floor badge on left + glowing pink heart emblem & white text strokes
    c.fill_rect(8, 12, 10, 16, pk[4])
    c.set(9, 13, wh[6])
    c.set(9, 15, wh[6])
    # Glowing pink heart + ribbon
    c.fill_rect(12, 13, 15, 15, pk[5])
    c.set(13, 14, wh[6])
    for tx in (17, 19, 21, 22):
        c.vline(tx, 13, 15, wh[6] if tx % 2 == 1 else pk[5])

    # --- TIER 4F (y=19..26): Electric Yellow & Crimson Retro Game Shop Lightbox ---
    c.hline(7, 24, 19, wh[6])
    c.fill_rect(7, 20, 24, 26, yl[5])
    c.stroke_rect(7, 20, 24, 26, rd[3])
    # "4F" crimson badge + pixel red/navy gamepad icon & bold shop kanji bars
    c.fill_rect(8, 21, 10, 25, rd[3])
    c.set(9, 22, yl[5])
    c.set(9, 24, wh[6])
    c.fill_rect(12, 22, 16, 24, nv[1])  # retro controller icon
    c.set(13, 23, wh[6])
    c.set(15, 23, rd[4])
    for tx in (18, 20, 22):
        c.vline(tx, 21, 24, rd[3])

    # --- TIER 3F (y=28..35): Neon Cyan & Deep Blue PC Parts / Arcade Lightbox ---
    c.hline(7, 24, 28, tl[5])
    c.fill_rect(7, 29, 24, 35, nv[0])
    c.stroke_rect(7, 29, 24, 35, tl[4])
    # "3F" cyan badge + glowing lightning/arcade emblem
    c.fill_rect(8, 30, 10, 34, bl[4])
    c.set(9, 31, wh[6])
    c.set(9, 33, tl[5])
    c.line(13, 30, 12, 32, yl[5])  # pixel lightning bolt
    c.line(12, 32, 14, 34, yl[5])
    for tx in (16, 18, 20, 22):
        c.vline(tx, 31, 33, tl[5] if tx in (16, 20) else wh[6])

    # --- TIER 2F (y=37..44): Vivid Green & White Gacha / Hobby Capsule Sign ---
    c.hline(7, 24, 37, wh[6])
    c.fill_rect(7, 38, 24, 44, wh[6])
    c.stroke_rect(7, 38, 24, 44, gr[3])
    c.fill_rect(8, 39, 10, 43, gr[4])
    c.set(9, 40, wh[6])
    # Two-tone red/white gacha capsule icon + green lettering
    c.fill_rect(12, 40, 14, 41, rd[4])
    c.fill_rect(12, 42, 14, 42, cw[3])
    for tx in (16, 18, 20, 22):
        c.vline(tx, 40, 42, gr[3] if tx != 20 else rd[3])

    # --- TIER 1F (y=46..53): Warm Crimson & Gold Tax-Free / Ramen Directory Sign ---
    c.hline(7, 24, 46, or_[5])
    c.fill_rect(7, 47, 24, 53, rd[3])
    c.stroke_rect(7, 47, 24, 53, yl[4])
    c.fill_rect(8, 48, 10, 52, yl[5])
    c.vline(9, 49, 51, rd[3])
    # Glowing white/gold entrance arrow + bold text
    for tx in (12, 14, 16, 18):
        c.vline(tx, 49, 51, wh[6])
    c.hline(20, 22, 50, yl[5])
    c.set(21, 49, yl[5])
    c.set(21, 51, yl[5])

    # 4. Heavy 3/4 Concrete & Steel Sidewalk Pylon Plinth Base (x=4..27, y=54..60)
    c.hline(4, 27, 54, cn[5])  # 3/4 sunlit concrete plinth top bevel
    c.hline(4, 27, 55, cn[4])
    c.fill_rect(4, 56, 27, 60, cn[2])
    c.stroke_rect(4, 54, 27, 60, kr[0])
    c.vline(5, 55, 59, cn[4])
    # Small steel electrical junction box & caution sticker on plinth front
    c.fill_rect(18, 56, 23, 59, st[3])
    c.stroke_rect(18, 56, 23, 59, kr[1])
    c.set(20, 57, yl[5])
    # Anchor bolt plates at base corners
    c.fill_rect(6, 59, 8, 60, st[3])
    c.fill_rect(23, 59, 25, 60, st[3])

    c.save("jp-j10-akiba-neon-totem")


ITEMS = [
    ("jp-j10-idol-goods-booth", 4, 3, "A"),
    ("jp-j10-idol-flower-stand", 2, 3, "A"),
    ("jp-j10-idol-poster-kiosk", 3, 3, "A"),
    ("jp-j10-akiba-street-flag", 2, 3, "A"),
    ("jp-j10-akiba-vending-otk", 3, 3, "A"),
    ("jp-j10-akiba-kebab-cart", 4, 3, "A"),
    ("jp-j10-akiba-ped-sign", 2, 2, "B"),
    ("jp-j10-akiba-ticket-shop", 3, 3, "A"),
    ("jp-j10-itasha-bicycle", 3, 2, "B"),
    ("jp-j10-akiba-neon-totem", 2, 4, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 376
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
        "J10 Akihabara Underground Idol, Live Goods & Chuo-dori Street - Batch j10_b08 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 12 + (280 - up.height) // 2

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

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_idol_goods_booth()
    gen_idol_flower_stand()
    gen_idol_poster_kiosk()
    gen_akiba_street_flag()
    gen_akiba_vending_otk()
    gen_akiba_kebab_cart()
    gen_akiba_ped_sign()
    gen_akiba_ticket_shop()
    gen_itasha_bicycle()
    gen_akiba_neon_totem()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
