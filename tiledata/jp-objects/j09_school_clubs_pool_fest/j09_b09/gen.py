#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J09 Japanese School Clubs, Pool, Sports Field & Cultural Festival — Batch j09_b09
(동아리실(부시쓰)·옥상 아지트·방과후 감성 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in living people
  - Authentic 3/4 top-down orthographic RPG perspective (top surface + front face + contact shadow)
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
# 1. jp-j09-clubroom-old-sofa (48x32, 3x2, Class B)
# 부실 낡은 천 소파와 쿠션 (Worn olive-brown fabric sofa, mismatched pillows, plaid blanket, NO people!)
# ==============================================================================
def gen_clubroom_old_sofa() -> None:
    c = Canvas(48, 32)
    ms = P["moss"]
    st = P["straw"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]
    rd = P["red"]
    yl = P["yellow"]
    nv = P["navy"]
    bl = P["blue"]
    cr = P["cream"]
    pk = P["pink"]

    # Ground contact shadow
    c.shadow_rect(3, 25, 45, 29, pv[0], pv[1])

    # Stubby dark wood legs (front + slightly recessed outer shadows)
    for lx in (5, 40):
        c.fill_rect(lx, 26, lx + 2, 28, dw[0])
        c.vline(lx + 1, 26, 27, wd[4])
        c.set(lx + 2, 27, wd[2])

    # --- 1. Padded Backrest (x=5..42, y=5..15) ---
    # 3/4 Top roll of backrest (y=5..9, 5px visible padded top depth)
    c.fill_rect(5, 5, 42, 15, ms[0])
    c.hline(5, 5, 5, TRANSPARENT)
    c.hline(42, 42, 5, TRANSPARENT)
    for y in range(6, 10):
        for x in range(6, 42):
            col = ms[4] if (x < 28 and y < 9) else ms[3]
            if y == 6:
                col = ms[3]
            c.set(x, y, col)
    # Front crown highlight along backrest top roll
    c.hline(6, 41, 9, ms[5])
    # 3-cushion backrest vertical seam indents
    for sx in (17, 30):
        c.vline(sx, 6, 15, ms[1])
        c.set(sx, 5, TRANSPARENT)
        c.set(sx, 6, ms[0])
        c.vline(sx + 1, 7, 14, ms[4])

    # Front face of backrest cushions (y=10..15)
    for y in range(10, 15):
        for x in range(6, 42):
            if x in (17, 30):
                continue
            col = ms[3] if y < 13 else ms[2]
            if x in (6, 41):
                col = ms[2]
            c.set(x, y, col)
    # Button tufts + worn stitched beige repair patch on middle cushion (x=22..26, y=10..13)
    c.set(11, 12, ms[1])
    c.set(12, 12, ms[4])
    c.set(36, 12, ms[1])
    c.fill_rect(22, 10, 26, 13, st[3])
    c.fill_rect(23, 11, 25, 12, st[4])
    for px in (22, 24, 26):
        c.set(px, 10, wd[2])
        c.set(px, 13, wd[2])

    # --- 2. Deep 3/4 Seat Cushions (x=9..38, y=15..20 -> 6px deep!) & Front Skirt (y=21..26) ---
    c.fill_rect(9, 15, 38, 26, ms[0])
    # 3/4 Seat cushion tops (y=15..20)
    for y in range(15, 21):
        for x in range(9, 39):
            col = ms[3] if (y == 15 or x > 32) else ms[4]
            if (x + y) % 5 == 0 and y < 20:
                col = ms[3]  # subtle woven fabric texture
            c.set(x, y, col)
    # Front piping cord of seat cushions at y=20
    c.hline(9, 38, 20, st[3])
    for sx in (18, 28):
        c.vline(sx, 15, 23, ms[1])
        c.vline(sx + 1, 16, 20, ms[4])

    # Front cushion thickness (y=21..23) + lower base frame/skirt (y=24..26)
    for x in range(9, 39):
        if x in (18, 28):
            continue
        c.set(x, 21, ms[2])
        c.set(x, 22, ms[3])
        c.set(x, 23, ms[1])
    c.hline(9, 38, 24, wd[2])
    c.hline(9, 38, 25, ms[1])
    c.hline(9, 38, 26, ms[0])

    # --- 3. Left & Right Padded Rolled Armrests (x=3..9, x=38..44, y=12..26) ---
    for ax0, ax1 in ((3, 8), (39, 44)):
        c.fill_rect(ax0, 12, ax1, 26, ms[0])
        c.set(ax0, 12, TRANSPARENT)
        c.set(ax1, 12, TRANSPARENT)
        # 5px deep 3/4 top of armrest (y=13..17)
        for y in range(13, 18):
            for x in range(ax0 + 1, ax1):
                c.set(x, y, ms[4] if x < ax1 - 1 else ms[3])
        c.hline(ax0 + 1, ax1 - 1, 17, ms[5])
        # Front rolled end of armrest (y=18..25)
        for y in range(18, 26):
            for x in range(ax0 + 1, ax1):
                col = ms[3] if y < 22 else ms[2]
                if y == 25:
                    col = ms[1]
                c.set(x, y, col)
        # Armrest spiral/piping highlight
        c.stroke_rect(ax0 + 2, 19, ax1 - 2, 23, ms[2])
        c.set(ax0 + 2, 19, st[3])

    # --- 4. Mismatched Throw Pillows & Draped Tartan Blanket (NO people!) ---
    # (a) Left crimson striped pillow leaning in corner (x=8..15, y=10..18)
    c.fill_rect(8, 11, 15, 18, rd[1])
    c.set(8, 11, TRANSPARENT)
    c.set(15, 11, TRANSPARENT)
    c.fill_rect(9, 11, 14, 17, rd[3])
    c.hline(9, 14, 11, rd[4])
    c.vline(9, 11, 16, rd[4])
    # Cream Nordic cross stripes on red pillow
    c.hline(9, 14, 14, cr[5])
    c.vline(11, 12, 17, cr[5])
    c.set(11, 14, cr[6])

    # (b) Second tilted mustard-gold cushion overlapping (x=14..20, y=12..18)
    c.fill_rect(14, 13, 20, 18, yl[1])
    c.set(14, 13, TRANSPARENT)
    c.fill_rect(15, 13, 19, 17, yl[4])
    c.hline(15, 18, 13, yl[5])
    c.set(17, 15, rd[3])  # cute stitched motif dot
    c.set(16, 16, yl[3])

    # (c) Right side folded red-and-navy tartan plaid blanket draped over seat & front skirt (x=28..38, y=15..26)
    # 3/4 blanket top on seat (y=15..20) + hanging front fold (y=20..25) + cream fringe tassels (y=26)
    c.fill_rect(28, 15, 37, 25, nv[0])
    for y in range(15, 25):
        for x in range(29, 37):
            gx = (x - 29) % 4
            gy = (y - 15) % 4
            if gx == 0 and gy == 0:
                col = yl[4]
            elif gx < 2 and gy < 2:
                col = rd[4] if y < 20 else rd[3]
            elif gx < 2 or gy < 2:
                col = rd[2] if y >= 20 else rd[3]
            else:
                col = nv[2] if y < 20 else nv[1]
            c.set(x, y, col)
    # Bright front fold crease at y=20
    for x in range(29, 37):
        if (x - 29) % 2 == 0:
            c.set(x, 20, rd[5])
    # Cream blanket tassels along bottom hem
    for tx in range(29, 37, 2):
        c.set(tx, 25, cr[5])
        c.set(tx, 26, cr[4])

    # (d) Sky-blue pastel cushion leaning against right armrest (x=33..39, y=10..17)
    c.fill_rect(33, 11, 39, 17, bl[1])
    c.set(33, 11, TRANSPARENT)
    c.set(39, 11, TRANSPARENT)
    c.fill_rect(34, 11, 38, 16, bl[4])
    c.hline(34, 38, 11, bl[5])
    c.set(36, 13, pk[4])
    c.set(36, 14, cr[6])

    c.save("jp-j09-clubroom-old-sofa")


# ==============================================================================
# 2. jp-j09-clubroom-bookshelf (48x48, 3x3, Class A)
# 부실 만화책·부활동 일지 책장 (Cluttered wooden shelf with manga, binders, trophy cup & archive boxes)
# ==============================================================================
def gen_clubroom_bookshelf() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    ch = P["cha"]
    st = P["straw"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    pk = P["pink"]
    tl = P["teal"]
    sl = P["steel"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 44, 46, pv[0], pv[1])

    # --- 1. Main Wooden Bookcase Body (x=6..41, y=9..44) ---
    c.fill_rect(6, 9, 41, 44, dw[0])

    # Authentic Class A 3/4 Top Plank (x=7..40, y=10..15 -> 6px flat top + front lip at y=15!)
    for y in range(10, 15):
        for x in range(7, 41):
            col = cd[5] if (x + y < 44) else cd[4]
            if y == 12 and x % 7 in (2, 3):
                col = cd[3]  # subtle wood grain streak
            c.set(x, y, col)
    c.hline(7, 40, 15, cd[6])  # bright front top edge lip
    c.hline(7, 40, 16, dw[1])  # under-eave shadow

    # Left & Right vertical side stiles (x=7..8, x=39..40) & base plinth (y=42..43)
    for y in range(16, 44):
        c.set(7, y, cd[4])
        c.set(8, y, wd[3])
        c.set(39, y, wd[3])
        c.set(40, y, cd[3])
    c.fill_rect(7, 42, 40, 43, wd[3])
    c.hline(7, 40, 42, cd[4])

    # Dark shelf cavity interior (x=9..38, y=17..41)
    c.fill_rect(9, 17, 38, 41, dw[1])
    for sy in (17, 26, 35):
        c.hline(9, 38, sy, dw[0])  # deep upper recess shadow under each shelf

    # Horizontal divider shelves at y=24..25 and y=33..34
    for sy in (24, 33):
        c.hline(8, 39, sy, cd[5])
        c.hline(8, 39, sy + 1, wd[3])

    # --- 2. Props on TOP of Bookshelf (Cardboard Archive Box, Dusty Trophy Cup, Tied Magazines) ---
    # (a) Left: Corrugated cardboard archive box ("OB資料", x=8..19, y=4..13)
    c.fill_rect(8, 4, 19, 13, dw[1])
    # 3/4 box top lid (y=5..7)
    c.fill_rect(9, 5, 18, 7, ch[6])
    c.hline(9, 18, 6, cr[4])  # packing tape across lid center
    c.hline(9, 18, 7, ch[6])
    # Front of cardboard box (y=8..12)
    c.fill_rect(9, 8, 18, 12, ch[5])
    c.vline(18, 8, 12, ch[4])
    # White paper label + dark kanji scribbles
    c.fill_rect(11, 9, 16, 11, wh[6])
    c.hline(12, 15, 10, dw[1])
    c.set(12, 9, rd[3])

    # (b) Center: Gleaming Golden Club Trophy Cup with winner ribbons (x=21..27, y=2..13)
    # Pedestal base (x=22..26, y=11..13)
    c.fill_rect(22, 11, 26, 13, dw[0])
    c.fill_rect(23, 11, 25, 12, dw[3])
    c.set(24, 12, yl[4])  # tiny brass plaque
    # Stem (y=9..10) + Cup bowl (x=22..26, y=3..8) + Handles (x=21, x=27)
    c.vline(24, 8, 10, yl[3])
    c.set(23, 10, yl[4])
    c.fill_rect(22, 3, 26, 7, yl[3])
    c.hline(22, 26, 3, yl[5])  # ellipse rim highlight
    c.vline(23, 4, 7, yl[5])
    c.vline(24, 4, 7, yl[4])
    c.vline(25, 4, 7, or_[3])
    # Curved handles
    c.vline(21, 4, 6, yl[4])
    c.vline(27, 4, 6, yl[2])
    # Red & white tournament ribbons hanging from left handle
    c.vline(21, 7, 10, rd[4])
    c.vline(22, 8, 10, wh[6])

    # (c) Right: Twine-tied stack of old manga magazines on top (x=29..39, y=6..13)
    c.fill_rect(29, 6, 39, 13, dw[1])
    # 3/4 magazine cover top (y=7..9)
    c.fill_rect(30, 7, 38, 9, cr[6])
    c.fill_rect(31, 7, 34, 8, rd[4])
    c.set(36, 8, bl[4])
    # Layered paper pages front (y=10..12)
    c.hline(30, 38, 10, wh[5])
    c.hline(30, 38, 11, cr[4])
    c.hline(30, 38, 12, wh[6])
    # Red twine cross-tie
    c.vline(34, 7, 12, rd[3])

    # --- 3. Shelf 1 (Top Bay y=17..23): Crammed Colorful Manga Tankobon Volumes ---
    manga_cols = [
        (wh[6], rd[4]),
        (wh[5], bl[4]),
        (yl[4], rd[3]),
        (pk[4], wh[6]),
        (wh[6], gr[4]),
        (tl[4], wh[6]),
        (or_[4], dw[1]),
        (wh[5], nv[3]),
        (rd[4], yl[5]),
    ]
    mx = 9
    for body_c, acc_c in manga_cols:
        c.vline(mx, 18, 23, body_c)
        c.vline(mx + 1, 18, 23, body_c)
        c.set(mx, 19, acc_c)
        c.set(mx + 1, 22, acc_c)
        mx += 2
    # Two leaning manga volumes (x=27..30)
    c.line(27, 23, 28, 18, bl[4])
    c.line(28, 23, 29, 18, bl[5])
    c.line(29, 23, 30, 19, pk[4])
    # Horizontal mini stack of 3 manga volumes on right (x=31..38, y=19..23)
    c.hline(32, 38, 19, yl[4])
    c.hline(32, 38, 20, wh[6])
    c.hline(32, 38, 21, rd[4])
    c.hline(32, 38, 22, wh[5])
    c.hline(32, 38, 23, tl[3])

    # --- 4. Shelf 2 (Middle Bay y=26..32): Club Logbook Ring Binders ("部誌") & Mascot/Clock ---
    # 5 thick King-Jim navy & steel logbook binders (3px wide each, x=9..23)
    binder_specs = [
        (nv[2], nv[3], rd[4]),
        (nv[1], nv[2], rd[4]),
        (nv[2], nv[3], yl[4]),
        (sl[3], sl[4], bl[4]),
        (nv[2], nv[3], gr[4]),
    ]
    bx = 9
    for idx_b, (b_dark, b_mid, tag_c) in enumerate(binder_specs):
        c.fill_rect(bx, 27, bx + 2, 32, b_mid)
        c.vline(bx + 2, 27, 32, b_dark)
        # White spine label + color index square + finger pull dot
        c.set(bx + 1, 28, wh[6])
        c.set(bx + 1, 29, tag_c)
        c.set(bx + 1, 31, dw[0])
        bx += 3
    # Middle-right: Small retro red cassette boombox / timer & green bookend (x=25..38, y=28..32)
    c.fill_rect(26, 29, 34, 32, rd[3])
    c.hline(26, 34, 29, rd[4])
    c.hline(28, 32, 28, sl[4])  # carry handle
    c.set(27, 31, dw[0])  # left speaker
    c.set(33, 31, dw[0])  # right speaker
    c.fill_rect(29, 30, 31, 31, cw[5])  # cassette window
    # Two reference dictionaries at right end (x=35..38)
    c.fill_rect(35, 27, 36, 32, gr[3])
    c.set(35, 28, yl[4])
    c.fill_rect(37, 27, 38, 32, ch[4])
    c.set(37, 29, cr[5])

    # --- 5. Shelf 3 (Bottom Bay y=35..41): Bundled Newspaper/Zines & Kraft Magazine File Boxes ---
    # Left: Stack of bundled club anthologies (x=9..18, y=37..41)
    c.fill_rect(9, 37, 18, 41, cr[5])
    c.hline(9, 18, 38, cr[3])
    c.hline(9, 18, 40, cr[3])
    c.vline(13, 37, 41, st[2])  # twine
    # Center: 3 magazine file holders (green, blue, cream, x=20..28, y=36..41)
    for fx, fc1, fc2 in ((20, tl[3], tl[4]), (23, bl[3], bl[4]), (26, cr[4], cr[5])):
        c.fill_rect(fx, 36, fx + 2, 41, fc2)
        c.vline(fx + 2, 36, 41, fc1)
        c.set(fx + 1, 38, wh[6])
        c.set(fx + 1, 40, dw[1])
    # Right: Cardboard storage box tucked into bottom right corner (x=30..38, y=36..41)
    c.fill_rect(30, 36, 38, 41, ch[4])
    c.hline(30, 38, 36, ch[6])  # lid rim
    c.hline(33, 35, 38, dw[1])  # hand-grip cutout slot
    c.fill_rect(31, 39, 33, 40, wh[6])

    c.save("jp-j09-clubroom-bookshelf")


# ==============================================================================
# 3. jp-j09-clubroom-mini-frg (32x48, 2x3, Class A)
# 부실 소형 냉장고와 전기포트 (Sticker-covered white mini fridge, electric kettle, cup ramen, mugs)
# ==============================================================================
def gen_clubroom_mini_frg() -> None:
    c = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    gr = P["green"]
    pk = P["pink"]
    or_ = P["orange"]
    gl = P["glass"]
    dw = P["darkwood"]

    # Ground contact shadow
    c.shadow_rect(4, 42, 28, 46, pv[0], pv[1])

    # Dark rubber appliance leveling feet
    for fx in (6, 23):
        c.fill_rect(fx, 42, fx + 2, 43, kr[0])
        c.set(fx + 1, 42, kr[2])

    # --- 1. White Mini-Refrigerator Body (x=5..26, y=16..42) ---
    c.fill_rect(5, 16, 26, 42, cw[0])
    c.set(5, 16, TRANSPARENT)
    c.set(26, 16, TRANSPARENT)

    # Authentic Class A 3/4 Top Surface (x=6..25, y=17..22 -> 6px deep top + bright front bezel!)
    for y in range(17, 22):
        for x in range(6, 26):
            col = wh[6] if (x + y < 40) else cw[5]
            if y == 17:
                col = cw[4]
            c.set(x, y, col)
    # Recessed top tray border groove
    c.stroke_rect(7, 18, 24, 21, cw[4])
    # Crisp bright rounded front bezel lip at y=22 + door-top gasket seam at y=23
    c.hline(6, 25, 22, wh[6])
    c.hline(6, 25, 23, cw[1])
    c.set(7, 23, sl[4])  # right/left hinge pin glint
    c.set(24, 23, sl[5])

    # Front Enamel Door Face (x=6..25, y=24..41)
    for y in range(24, 42):
        for x in range(6, 26):
            if x == 25 or y == 41:
                col = cw[3]
            elif x == 6:
                col = wh[6]
            elif x + y < 56:
                col = wh[6]
            else:
                col = wh[5]
            c.set(x, y, col)

    # Recessed top-left pocket handle (x=7..12, y=24..25)
    c.hline(7, 12, 24, cw[0])
    c.hline(7, 12, 25, cw[2])

    # --- 2. Clubroom Stickers, Magnets & Post-it Notes on Fridge Door ---
    # (a) Rock band lightning sticker (x=8..12, y=27..30)
    c.fill_rect(8, 27, 12, 30, kr[1])
    c.set(10, 27, yl[5])
    c.set(9, 28, yl[4])
    c.set(10, 29, rd[4])
    c.set(11, 28, rd[4])

    # (b) Yellow memo sticky note ("私物! 食べるな") held by red button magnet (x=15..20, y=26..30)
    c.fill_rect(15, 27, 20, 30, yl[5])
    c.hline(15, 20, 30, yl[4])
    c.set(17, 26, rd[4])  # round red magnet
    c.hline(16, 19, 28, kr[1])
    c.hline(16, 18, 29, rd[3])

    # (c) Green mascot frog sticker (x=9..12, y=33..36)
    c.fill_rect(9, 34, 12, 36, gr[4])
    c.set(9, 33, gr[5])
    c.set(12, 33, gr[5])
    c.set(9, 34, wh[6])
    c.set(12, 34, wh[6])
    c.hline(10, 11, 35, pk[4])

    # (d) Blue wave/cola round sticker + pink star magnet (x=16..22, y=33..38)
    c.fill_rect(17, 33, 21, 37, bl[4])
    c.set(17, 33, wh[5])
    c.set(21, 33, wh[5])
    c.set(17, 37, wh[5])
    c.set(21, 37, wh[5])
    c.hline(18, 20, 35, wh[6])
    c.set(19, 34, bl[5])
    # Orange & pink mini stickers near bottom-left
    c.fill_rect(13, 38, 15, 39, or_[4])
    c.set(22, 30, pk[4])
    c.set(23, 30, pk[3])

    # --- 3. Props on TOP of Mini-Fridge (Electric Kettle, Cup Ramen Stack, Colorful Mugs) ---
    # (a) Left: White & charcoal electric hot-water kettle (x=6..14, y=8..19)
    # Power base disc (x=7..13, y=18..19)
    c.fill_rect(7, 18, 13, 19, kr[1])
    c.hline(8, 12, 18, kr[3])
    c.set(12, 19, rd[4])  # glowing boil indicator LED
    # Kettle pitcher body (x=8..12, y=9..17) + spout (x=7, y=9..10) + D-handle (x=13..14, y=10..15)
    c.fill_rect(8, 9, 12, 17, cw[3])
    c.fill_rect(8, 10, 11, 17, wh[6])
    c.vline(12, 10, 17, cw[3])
    # Hinged dark lid (x=8..12, y=8..9)
    c.hline(8, 12, 8, kr[2])
    c.hline(9, 11, 8, kr[4])
    c.set(7, 9, wh[6])  # pouring spout lip
    c.set(7, 10, cw[4])
    # Glowing blue water-level gauge window (x=10, y=11..15)
    c.vline(10, 11, 15, gl[4])
    c.set(10, 12, gl[6])
    # Curved black handle on right
    c.hline(12, 13, 10, kr[1])
    c.vline(14, 11, 14, kr[1])
    c.hline(12, 13, 15, kr[1])

    # (b) Center-Right: Stacked 2 Cup-Ramen Noodles (x=16..21, y=7..18)
    # Bottom cup (y=13..18)
    c.fill_rect(16, 13, 21, 18, cw[3])
    c.fill_rect(17, 13, 20, 18, wh[6])
    c.hline(16, 21, 14, rd[4])
    c.hline(17, 20, 16, rd[3])
    # Top cup stacked above (y=7..12) with golden foil peel-back lid!
    c.fill_rect(16, 8, 21, 12, cw[3])
    c.fill_rect(17, 8, 20, 12, wh[6])
    c.hline(16, 21, 7, yl[4])  # golden foil lid ellipse
    c.hline(17, 20, 7, yl[5])
    c.hline(16, 21, 9, rd[4])  # classic red Nissin band
    c.set(18, 10, yl[4])
    c.set(19, 10, rd[3])

    # (c) Front-Right: Two Colorful Clubroom Ceramic Mugs (sky-blue & coral-pink, x=14..25, y=15..21)
    # Sky-blue mug tucked slightly left-front of ramen stack (x=14..17, y=16..20)
    c.fill_rect(14, 16, 17, 20, bl[3])
    c.vline(14, 17, 19, bl[5])
    c.vline(15, 17, 19, bl[4])
    c.hline(14, 17, 16, wh[6])
    c.hline(15, 16, 16, dw[2])
    c.vline(13, 17, 19, bl[4])  # left handle
    # Coral-pink mug on front-right (x=21..24, y=15..20) + handle at x=25
    c.fill_rect(21, 15, 24, 20, pk[3])
    c.vline(21, 16, 19, pk[4])
    c.vline(22, 16, 19, pk[5])
    c.hline(21, 24, 15, wh[6])  # mug rim
    c.hline(22, 23, 15, dw[2])  # dark tea inside rim
    c.vline(25, 16, 18, pk[4])  # mug handle

    c.save("jp-j09-clubroom-mini-frg")


# ==============================================================================
# 4. jp-j09-clubroom-whitebd (48x32, 3x2, Class A)
# 부실 전략·일정 화이트보드 (Wheeled dry-erase board with red/blue diagram, countdown calendar & magnets)
# ==============================================================================
def gen_clubroom_whitebd() -> None:
    c = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    kr = P["kuro"]
    pv = P["pavement"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    or_ = P["orange"]

    # Ground contact shadow spanning wheeled base feet
    c.shadow_rect(4, 25, 44, 30, pv[0], pv[1])

    # --- 1. 3/4 Wheeled Steel Stand Base & Lower Supply Shelf (x=5..42, y=21..29) ---
    # Left & Right front-to-back T-feet angled in 3/4 orthographic offset:
    # Rear caster wheels at y=24..25, Front caster wheels at y=28..29
    for side_x in (6, 40):
        # Rear foot branch + wheel
        c.fill_rect(side_x, 23, side_x + 1, 25, sl[2])
        c.fill_rect(side_x, 25, side_x + 1, 26, kr[1])
        # Vertical main upright leg + front extension foot
        c.fill_rect(side_x, 12, side_x + 1, 28, sl[3])
        c.vline(side_x, 12, 27, sl[5])
        # Front protruding foot bar + caster wheel
        fx = side_x - 1 if side_x < 24 else side_x + 1
        c.fill_rect(min(side_x, fx), 26, max(side_x + 1, fx), 27, sl[4])
        c.fill_rect(fx, 28, fx + 1 if fx < 24 else fx, 29, kr[0])
        c.set(fx, 28, kr[2])

    # Lower 3/4 horizontal steel storage shelf between legs (x=8..39, y=24..26)
    c.fill_rect(8, 24, 39, 26, sl[1])
    c.hline(8, 39, 24, sl[4])  # 3/4 shelf top surface
    c.hline(8, 39, 25, sl[3])
    # Spray cleaner bottle & extra marker box resting on lower shelf
    c.fill_rect(12, 22, 17, 24, bl[4])
    c.hline(12, 17, 22, wh[6])
    c.fill_rect(31, 21, 33, 24, wh[6])
    c.set(32, 20, rd[4])  # spray nozzle

    # --- 2. Main Whiteboard Panel & Aluminum Frame with 3/4 Top Hood/Cap (x=6..41, y=2..22) ---
    c.fill_rect(6, 2, 41, 22, sl[1])
    # 3/4 Aluminum top cap / header rail (y=2..5 -> 4px thick top frame + clip bar!)
    c.hline(7, 40, 2, sl[4])
    c.hline(7, 40, 3, sl[6])
    c.hline(7, 40, 4, wh[6])  # bright front top bevel
    c.hline(7, 40, 5, sl[2])  # eave shadow onto top of board
    # Corner plastic caps (dark charcoal)
    for cx in (6, 40):
        c.fill_rect(cx, 2, cx + 1, 4, kr[2])
        c.set(cx, 2, kr[3])

    # Side aluminum bezels
    c.vline(7, 5, 19, sl[5])
    c.vline(40, 5, 19, sl[4])

    # Glossy White Dry-Erase Board Surface (x=8..39, y=6..19)
    for y in range(6, 20):
        for x in range(8, 40):
            col = wh[6]
            if x + y < 20:
                col = cw[5]
            elif y == 6:
                col = cw[4]
            c.set(x, y, col)

    # --- 3. Sketched Club Strategy Diagram & Countdown Schedule on Board ---
    # (a) Left Half (x=9..24, y=7..18): Tournament / Tactical Court Formation Diagram
    c.stroke_rect(9, 8, 23, 17, cw[3])
    c.vline(16, 8, 17, cw[3])  # center court line
    # Red team nodes + tactical arrow
    for rx, ry in ((11, 10), (12, 15), (14, 12)):
        c.set(rx, ry, rd[4])
    c.line(14, 12, 19, 10, rd[3])
    c.set(19, 10, rd[4])
    c.set(18, 9, rd[4])
    # Blue opponent markers + curved defense arrow
    for bx, by in ((20, 12), (21, 15), (18, 14)):
        c.set(bx, by, bl[4])
    c.line(12, 15, 17, 16, bl[3])

    # (b) Right Half (x=25..38, y=7..18): Countdown Header ("大会まで7日!") + Grid Calendar + Magnets
    # Red marker banner box at top-right (x=26..37, y=7..9)
    c.fill_rect(26, 7, 37, 9, rd[4])
    c.hline(27, 35, 8, wh[6])
    # Weekly schedule grid below (x=26..34, y=11..17)
    c.stroke_rect(26, 11, 34, 17, cw[2])
    c.hline(26, 34, 14, cw[2])
    c.vline(29, 11, 17, cw[2])
    c.vline(32, 11, 17, cw[2])
    # Circled red tournament date cell
    c.fill_rect(32, 14, 34, 16, rd[4])
    c.set(33, 15, wh[6])
    c.set(27, 12, bl[3])
    c.set(30, 15, gr[3])

    # Yellow paper memo pinned on far right with colorful round magnets (x=35..38, y=11..16)
    c.fill_rect(35, 12, 38, 16, yl[5])
    c.hline(36, 37, 14, kr[2])
    # Row of 3 colorful button magnets (blue, green, orange)
    c.set(36, 11, bl[4])
    c.set(10, 7, gr[4])
    c.set(24, 7, or_[4])
    c.set(24, 9, yl[4])

    # --- 4. Protruding 3/4 Front Aluminum Marker Tray (x=7..40, y=19..22 -> 4px tray with markers & eraser!) ---
    c.hline(7, 40, 19, sl[2])
    c.hline(7, 40, 20, wh[6])  # bright 3/4 top lip of protruding tray
    c.hline(7, 40, 21, sl[5])
    c.hline(7, 40, 22, sl[2])
    # Yellow/black felt whiteboard eraser resting in tray (x=11..15, y=18..20)
    c.fill_rect(11, 18, 15, 19, yl[4])
    c.hline(11, 15, 18, yl[5])
    c.hline(11, 15, 20, kr[1])
    # Red & blue dry-erase markers lying horizontally in tray
    c.hline(18, 22, 19, wh[6])
    c.set(18, 19, rd[4])
    c.set(19, 19, rd[4])
    c.hline(25, 29, 19, wh[6])
    c.set(28, 19, bl[4])
    c.set(29, 19, bl[4])

    c.save("jp-j09-clubroom-whitebd")


# ==============================================================================
# 5. jp-j09-clubroom-door-sign (48x48, 3x3, Class A)
# 동아리실 문패 달린 출입문 (Weathered half-open clubroom door, hanging plaque, recruitment flyer, NO people!)
# ==============================================================================
def gen_clubroom_door_sign() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    cc = P["concrete"]
    pv = P["pavement"]
    gl = P["glass"]
    wh = P["white"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]
    st = P["straw"]
    sl = P["steel"]

    # Contact shadows under left & right wall piers + door threshold (leaving open walkthrough clean)
    c.shadow_rect(4, 42, 24, 46, pv[0], pv[1])
    c.shadow_rect(33, 42, 44, 46, pv[0], pv[1])
    c.hline(24, 33, 44, pv[1])

    # --- 1. Class A Thick 3/4 Corridor Wall Top Slab / Lintel (x=5..42, y=4..11 -> 7px flat top!) ---
    c.fill_rect(5, 4, 42, 11, dw[0])
    # Concrete/plaster wall core slab framed by aged cedar top molding
    for y in range(5, 10):
        for x in range(6, 42):
            if y in (5, 9) or x in (6, 41):
                col = cd[5] if (x + y < 44) else cd[4]
            else:
                col = cc[6] if (x + y < 42) else cc[5]
            c.set(x, y, col)
    # Crisp bright front cornice lip at y=10 + under-cornice eave shadow at y=11
    c.hline(6, 41, 10, cd[6])
    c.hline(6, 41, 11, dw[1])

    # --- 2. Left & Right Weathered Club-Building Wall Piers (x=5..12, x=35..42, y=12..43) ---
    for px0, px1 in ((5, 12), (35, 42)):
        c.fill_rect(px0, 12, px1, 43, dw[0])
        # Upper vintage school cream plaster wall (y=12..29)
        for y in range(12, 30):
            for x in range(px0 + 1, px1):
                col = cr[5] if (x + y < 52) else cr[4]
                if y == 12:
                    col = cr[3]
                c.set(x, y, col)
        # Chair rail molding at y=30
        c.hline(px0 + 1, px1 - 1, 30, cd[5])
        c.hline(px0 + 1, px1 - 1, 31, wd[2])
        # Lower vertical cedar wainscoting tongue-and-groove planks (y=32..41)
        for y in range(32, 42):
            for x in range(px0 + 1, px1):
                col = wd[4] if ((x - px0) % 2 == 1) else cd[3]
                if y == 41:
                    col = wd[2]
                c.set(x, y, col)
        # Baseboard (y=42)
        c.hline(px0 + 1, px1 - 1, 42, dw[2])

    # Doorway wooden jamb frame & overhead transom window (x=12..35, y=12..43)
    c.vline(12, 12, 43, dw[0])
    c.vline(13, 12, 43, wd[3])
    c.vline(34, 12, 43, wd[3])
    c.vline(35, 12, 43, dw[0])

    # Transom window bar across doorway top (x=13..34, y=12..17)
    c.fill_rect(14, 12, 33, 16, dw[1])
    for gx0, gx1 in ((15, 22), (25, 32)):
        c.fill_rect(gx0, 13, gx1, 15, gl[2])
        c.set(gx0 + 1, 13, gl[5])
        c.set(gx0 + 2, 14, gl[4])
    c.vline(23, 12, 16, wd[3])
    c.vline(24, 12, 16, cd[4])
    c.hline(13, 34, 17, cd[5])
    c.hline(13, 34, 18, dw[0])

    # Low wooden sliding-door floor track across threshold (x=13..34, y=42..43)
    c.hline(13, 34, 42, cd[4])
    c.hline(13, 34, 43, dw[1])

    # --- 3. Half-Open Weathered Wooden Sliding Door Leaf on Left Side (x=14..24, y=19..42) ---
    # Note: Right half (x=25..33, y=19..41) remains completely OPEN transparent walkthrough (NO people!)
    c.fill_rect(14, 19, 24, 42, dw[0])
    for y in range(19, 42):
        for x in range(14, 24):
            c.set(x, y, cd[4] if x < 22 else wd[3])
    # Frosted/blue school door window pane (x=16..22, y=21..29) with wood muntin crossbar
    c.stroke_rect(15, 20, 22, 30, wd[2])
    c.fill_rect(16, 21, 21, 29, gl[3])
    for d in range(5):
        c.set(16 + d, 25 - d, gl[6])
        if 17 + d <= 21:
            c.set(17 + d, 25 - d, gl[5])
    c.hline(16, 21, 25, wd[3])  # horizontal window muntin bar
    # Lower recessed wooden door panel (x=16..21, y=32..40)
    c.stroke_rect(16, 32, 21, 40, wd[2])
    c.fill_rect(17, 33, 20, 39, cd[3])
    c.vline(17, 33, 39, cd[5])
    # Brass recessed sliding-door finger pull (x=22..23, y=31..33)
    c.fill_rect(22, 31, 23, 33, yl[2])
    c.set(22, 32, yl[5])
    # Subtle drop shadow edge cast by open door onto floor rail
    c.set(25, 42, dw[1])

    # --- 4. Wooden Hanging Club-Name Plaque ("文芸研究部") & Taped Recruitment Flyer ---
    # (a) Protruding iron bracket + hanging wooden clubroom plaque on left pier (x=6..11, y=15..27)
    c.hline(6, 11, 15, sl[2])  # iron bracket bar
    c.set(7, 16, sl[4])  # left chain hook
    c.set(10, 16, sl[4])  # right chain hook
    c.fill_rect(6, 17, 11, 27, dw[1])
    c.fill_rect(7, 18, 10, 26, cd[6])
    c.vline(10, 18, 26, cd[5])
    # Crisp dark vertical calligraphy strokes ("동아리 문패")
    for ky in (19, 21, 23, 25):
        c.hline(8, 9, ky, dw[0])
    c.vline(8, 19, 25, dw[0])
    c.set(9, 25, rd[3])  # tiny red club seal stamp at bottom of plaque!

    # (b) Overhead room number plate centered above transom ("204", x=21..26, y=13..15)
    c.fill_rect(21, 13, 26, 15, wh[6])
    c.stroke_rect(21, 13, 26, 15, sl[2])
    c.set(22, 14, bl[2])
    c.set(24, 14, bl[2])
    c.set(25, 14, bl[2])

    # (c) Taped Colorful "部員募集中!" Recruitment Flyer on Right Pier (x=36..41, y=17..27)
    c.fill_rect(36, 18, 41, 26, wh[6])
    c.vline(41, 18, 26, cr[4])
    # Red header stripe + yellow star + blue text lines
    c.hline(37, 40, 19, rd[4])
    c.fill_rect(37, 21, 38, 22, yl[4])
    c.hline(39, 40, 21, bl[4])
    c.hline(37, 40, 23, bl[3])
    c.hline(37, 39, 25, rd[3])
    # 2 tan masking-tape corner strips holding the flyer
    c.set(36, 17, st[4])
    c.set(37, 18, st[5])
    c.set(41, 17, st[4])
    c.set(40, 26, st[4])

    c.save("jp-j09-clubroom-door-sign")


# ==============================================================================
# 6. jp-j09-clubroom-shoe-box (32x32, 2x2, Class B)
# 부실 입구 운동화·가방 더미 (Low wooden shoe rack crowded with sneakers & bulky navy enamel sports bag)
# ==============================================================================
def gen_clubroom_shoe_box() -> None:
    c = Canvas(32, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    yl = P["yellow"]
    gr = P["green"]
    kr = P["kuro"]
    sl = P["steel"]

    # Ground contact shadow
    c.shadow_rect(2, 24, 30, 29, pv[0], pv[1])

    # --- 1. Low Wooden 2-Tier Clubroom Shoe Rack (x=3..20, y=10..26) ---
    c.fill_rect(3, 10, 20, 26, dw[0])

    # 3/4 Top Plank (x=4..19, y=11..15 -> 5px flat top + front lip at y=15!)
    for y in range(11, 15):
        for x in range(4, 20):
            col = cd[5] if (x + y < 28) else cd[4]
            if y == 13 and x % 5 == 0:
                col = cd[3]
            c.set(x, y, col)
    c.hline(4, 19, 15, cd[6])

    # Front 2-row x 2-column cubbies (y=16..25)
    c.fill_rect(5, 16, 18, 25, dw[1])
    c.vline(4, 16, 25, cd[4])
    c.vline(19, 16, 25, wd[3])
    c.vline(11, 16, 25, wd[4])  # center vertical divider
    c.vline(12, 16, 25, dw[2])
    c.hline(4, 19, 20, cd[5])  # middle horizontal shelf
    c.hline(4, 19, 21, wd[3])
    c.hline(4, 19, 25, cd[4])  # bottom base plank

    # Sneakers stuffed inside cubbyholes:
    # Top-left cubby (x=5..10, y=17..19): white & green gym shoes
    c.fill_rect(6, 18, 7, 19, wh[6])
    c.set(6, 19, gr[4])
    c.fill_rect(9, 18, 10, 19, wh[5])
    c.set(9, 19, gr[4])
    # Top-right cubby (x=13..18, y=17..19): brown school loafers
    c.fill_rect(14, 18, 15, 19, wd[4])
    c.fill_rect(16, 18, 17, 19, wd[3])
    # Bottom-left cubby (x=5..10, y=22..24): red cleats
    c.fill_rect(6, 23, 7, 24, rd[4])
    c.set(6, 24, wh[6])
    c.fill_rect(8, 23, 9, 24, rd[3])
    # Stray white/blue sneaker left casually on floor in front of rack (x=5..9, y=26..28)
    c.fill_rect(5, 26, 9, 28, kr[1])
    c.fill_rect(5, 26, 8, 27, wh[6])
    c.set(7, 26, bl[4])
    c.hline(5, 8, 28, cw[4])

    # --- 2. Two Pairs of Athletic Sneakers Sitting on TOP of Shoe Rack (y=6..14) ---
    # Pair A (left, x=5..11, y=7..13): Classic White-and-Red Track Sneakers
    for sx, sy in ((5, 8), (8, 9)):
        c.fill_rect(sx, sy, sx + 2, sy + 4, rd[2])
        c.fill_rect(sx, sy, sx + 2, sy + 3, wh[6])
        c.hline(sx, sx + 2, sy + 1, rd[4])  # red laces/stripe
        c.hline(sx, sx + 2, sy + 3, rd[4])  # red toe band
        c.hline(sx, sx + 2, sy + 4, wh[5])  # rubber sole
    # Pair B (right, x=12..18, y=7..13): Bright Blue-and-Yellow Running Shoes
    for sx, sy in ((12, 8), (15, 8)):
        c.fill_rect(sx, sy, sx + 2, sy + 4, nv[1])
        c.fill_rect(sx, sy, sx + 2, sy + 3, bl[4])
        c.set(sx + 1, sy, kr[1])  # shoe collar opening
        c.set(sx + 1, sy + 1, yl[4])  # yellow lightning stripe
        c.hline(sx, sx + 2, sy + 3, wh[6])  # white toe cap

    # --- 3. Crimson Drawstring Gym Bag & Bulky Navy Enamel Sports Duffel Bag (x=17..29, y=10..28) ---
    # Rear crimson drawstring shoe sack leaning against wall/rack (x=21..27, y=10..16)
    c.fill_rect(21, 11, 27, 16, rd[1])
    c.fill_rect(22, 11, 26, 15, rd[3])
    c.hline(22, 25, 11, rd[4])
    c.set(24, 10, wh[5])  # drawstring cord knot

    # Iconic Bulky Glossy Navy-and-White Enamel Club Bag ("エナメルバッグ", x=17..29, y=15..27)
    c.fill_rect(17, 15, 29, 27, nv[0])
    c.set(17, 15, TRANSPARENT)
    c.set(29, 15, TRANSPARENT)
    # 3/4 Top of plump rectangular sports bag (y=16..19 -> 4px top with zipper & glossy sheen!)
    for y in range(16, 20):
        for x in range(18, 29):
            col = nv[3] if x < 26 else nv[2]
            c.set(x, y, col)
    c.hline(19, 27, 17, kr[1])  # top zipper track
    c.set(22, 17, sl[6])  # silver zipper pull
    # Glossy enamel specular highlight + rounded white piping seam around front pocket!
    c.hline(19, 22, 16, nv[4])
    c.set(20, 16, wh[6])
    c.hline(19, 27, 20, wh[6])
    c.hline(19, 27, 26, cw[4])
    c.vline(18, 21, 25, wh[6])
    c.vline(28, 21, 25, cw[3])
    c.fill_rect(19, 21, 27, 25, nv[2])
    c.hline(19, 26, 21, nv[3])
    # Bold white & gold athletic brand emblem across front pocket
    c.hline(20, 26, 23, wh[6])
    c.fill_rect(20, 23, 22, 24, yl[4])
    c.set(25, 24, rd[4])
    # Black padded shoulder strap looped over front-left onto floor
    c.vline(17, 18, 26, kr[1])
    c.hline(15, 17, 27, kr[1])
    c.set(16, 27, kr[3])

    c.save("jp-j09-clubroom-shoe-box")


# ==============================================================================
# 7. jp-j09-club-equipment-bx (48x32, 3x2, Class B)
# 문화제 준비 골판지·물감 상자 (Cardboard boxes overflowing with paint cans, blue tape, scissors & posterboard)
# ==============================================================================
def gen_club_equipment_bx() -> None:
    c = Canvas(48, 32)
    ch = P["cha"]
    st = P["straw"]
    dw = P["darkwood"]
    pv = P["pavement"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    gr = P["green"]
    pk = P["pink"]
    or_ = P["orange"]
    tl = P["teal"]

    # Ground contact shadow
    c.shadow_rect(3, 24, 45, 29, pv[0], pv[1])

    # --- 1. Rear Painted Posterboards & Rolled Banner Tube (x=25..44, y=4..20) ---
    # Hand-painted Bunkasai posterboard leaning upright in rear (x=26..40, y=5..19)
    c.fill_rect(26, 5, 40, 19, dw[1])
    c.fill_rect(27, 6, 39, 18, wh[6])  # white posterboard margin
    c.fill_rect(28, 7, 38, 16, bl[4])  # painted sky-blue background
    c.hline(28, 37, 7, bl[5])
    # Painted yellow festival star/sun, pink accents & red banner letters
    c.fill_rect(29, 8, 31, 10, yl[5])
    c.set(30, 9, or_[4])
    c.hline(33, 37, 9, rd[4])
    c.hline(33, 36, 11, wh[6])
    c.fill_rect(30, 12, 35, 14, pk[4])
    c.set(36, 13, yl[4])

    # Rolled white/kraft banner paper cylinder sticking diagonally out on far right (x=40..44, y=4..16)
    c.line(40, 15, 43, 5, cr[4])
    c.line(41, 15, 44, 5, wh[6])
    c.line(42, 16, 44, 7, cr[5])
    c.set(43, 4, dw[2])  # hollow rolled paper core

    # --- 2. Main Left Open Corrugated Cardboard Box Overflowing with Paint Cans (x=4..26, y=10..27) ---
    # Dark interior mouth of open cardboard box (x=6..24, y=11..17 -> 7px 3/4 opening!)
    c.fill_rect(6, 11, 24, 27, dw[0])
    c.fill_rect(7, 12, 23, 17, ch[2])
    c.hline(7, 23, 11, ch[5])  # rear cardboard rim

    # Paint cans & brush bundle inside left box (drawn before front folded flap!)
    # (a) Silver tin of bright RED paint (x=8..13, y=8..16)
    c.fill_rect(8, 9, 13, 16, sl[2])
    c.fill_rect(9, 10, 12, 16, sl[5])
    c.hline(9, 12, 8, sl[6])
    c.hline(9, 12, 9, rd[4])  # open red paint pool ellipse!
    c.vline(10, 10, 13, rd[4])  # red paint drip down side of tin
    c.set(10, 14, rd[3])
    # (b) Tin of sunny YELLOW paint (x=14..18, y=9..16)
    c.fill_rect(14, 10, 18, 16, sl[3])
    c.fill_rect(15, 10, 17, 16, sl[6])
    c.hline(15, 17, 9, yl[5])
    c.hline(15, 17, 10, yl[4])
    c.vline(16, 11, 13, yl[4])
    # (c) Bundle of wooden paintbrushes & paint roller sticking out right corner (x=19..23, y=6..16)
    c.vline(20, 7, 15, cd_c := P["cedar"][5])
    c.fill_rect(19, 6, 21, 7, tl[4])  # cyan-dipped bristles
    c.vline(22, 8, 15, P["cedar"][4])
    c.fill_rect(22, 7, 23, 8, pk[4])  # pink-dipped bristles

    # Splayed open cardboard side flaps (left x=3..6, right x=24..26) & folded-down front flap (y=17..20)
    c.fill_rect(3, 12, 6, 16, ch[5])
    c.stroke_rect(3, 12, 6, 16, ch[2])
    c.fill_rect(24, 12, 26, 16, ch[4])
    c.stroke_rect(24, 12, 26, 16, ch[2])

    # Front cardboard box wall (x=7..23, y=18..26) + overhanging front folded flap (x=6..24, y=17..19)
    for y in range(20, 27):
        for x in range(7, 24):
            c.set(x, y, ch[5] if x < 21 else ch[4])
    c.hline(7, 23, 20, ch[2])  # shadow cast by folded-down front flap!
    c.fill_rect(6, 17, 24, 19, ch[6])
    c.hline(6, 24, 17, cr[5])  # bright crease highlight
    c.hline(6, 24, 19, ch[4])
    # Black marker label ("2-B 文化祭") & red up-arrows on front of cardboard box
    c.hline(9, 15, 22, dw[1])
    c.hline(9, 13, 24, dw[1])
    c.vline(20, 22, 25, rd[3])
    c.vline(22, 22, 25, rd[3])

    # --- 3. Right Smaller Supply Box with Blue Painter's Tape Rolls & Scissors (x=26..43, y=15..27) ---
    c.fill_rect(26, 15, 43, 27, dw[0])
    # 3/4 Open interior mouth (x=27..42, y=16..19 -> 4px deep dark kraft cavity so tools pop!)
    c.fill_rect(27, 16, 42, 19, dw[1])
    c.hline(27, 42, 15, st[4])

    # Stacked Blue Painter's Masking Tape Rolls inside right box (x=28..35, y=13..18)
    for tx, ty in ((28, 15), (31, 13)):
        c.fill_rect(tx, ty, tx + 4, ty + 3, bl[2])
        c.hline(tx + 1, tx + 3, ty, bl[5])
        c.hline(tx, tx + 4, ty + 1, bl[4])
        c.hline(tx + 1, tx + 3, ty + 3, bl[3])
        c.fill_rect(tx + 1, ty + 1, tx + 3, ty + 2, cr[4])  # cardboard tape core!

    # Craft Scissors with orange handle loops & gleaming steel blades sticking up (x=36..41, y=11..18)
    c.fill_rect(36, 11, 40, 13, dw[0])
    c.fill_rect(36, 11, 37, 12, or_[4])  # left finger loop
    c.fill_rect(39, 11, 40, 12, or_[5])  # right finger loop
    c.line(37, 18, 39, 13, sl[6])
    c.line(39, 18, 37, 13, wh[6])
    c.set(38, 15, kr_p := P["kuro"][1])  # pivot screw

    # Front wall of right kraft box (x=27..42, y=20..26) with tan packing tape
    c.hline(27, 42, 19, st[5])  # bright front lip
    for y in range(20, 27):
        for x in range(27, 43):
            c.set(x, y, st[3] if x < 40 else st[2])
    c.fill_rect(33, 19, 36, 23, cr[5])  # vertical packing tape tab
    # Colorful paint splatters on right box front
    c.set(29, 23, pk[4])
    c.set(30, 24, yl[4])
    c.set(39, 22, gr[4])

    # Foreground floor detail: stray blue painter's tape ring & green paint tube (x=21..28, y=25..28)
    c.fill_rect(22, 25, 26, 28, bl[3])
    c.hline(23, 25, 25, bl[5])
    c.hline(23, 25, 26, cr[5])
    c.hline(23, 25, 27, bl[4])

    c.save("jp-j09-club-equipment-bx")


# ==============================================================================
# 8. jp-j09-occult-club-table (48x32, 3x2, Class B)
# 오컬트 연구부 원탁과 수정구 (Deep purple draped table, glowing crystal ball, tarot cards, candlesticks, mystery files)
# ==============================================================================
def gen_occult_club_table() -> None:
    c = Canvas(48, 32)
    ik = P["ink"]
    rt = P["rooftile"]
    pk = P["pink"]
    pv = P["pavement"]
    dw = P["darkwood"]
    yl = P["yellow"]
    or_ = P["orange"]
    gl = P["glass"]
    tl = P["teal"]
    wh = P["white"]
    cr = P["cream"]
    st = P["straw"]
    rd = P["red"]
    bl = P["blue"]

    # Oval ground contact shadow under round occult table
    c.shadow_oval(23.5, 25.5, 18.5, 4.2, pv[0], pv[1])

    # Carved dark wood cabriole legs peeking below velvet hem
    for lx in (11, 23, 35):
        c.fill_rect(lx, 26, lx + 1, 28, dw[0])
        c.set(lx, 27, dw[3])

    # --- 1. Draped Deep Purple Velvet Round Table Skirt (x=7..40, y=15..26) ---
    for y in range(15, 27):
        half_w = 16.5 if y < 24 else (15.5 if y == 24 else 14.0)
        for x in range(7, 41):
            if abs(x - 23.5) <= half_w:
                fold = (x - 7) % 4
                if y == 26 or abs(x - 23.5) > half_w - 1.0:
                    col = ik[0]
                elif fold == 0:
                    col = ik[1]
                elif fold == 1:
                    col = rt[1]  # rich royal plum (#562945)
                elif fold == 2:
                    col = pk[1]  # mystic amethyst highlight (#6a3050)
                else:
                    col = ik[2]
                c.set(x, y, col)

    # Golden astrological star & crescent embroidery trim along bottom of purple skirt (y=24..25)
    for x in range(10, 38):
        if (x - 10) % 4 == 0:
            c.set(x, 24, yl[4])
        elif (x - 10) % 2 == 1:
            c.set(x, 25, yl[2])

    # --- 2. 3/4 Elliptical Deep Purple Tabletop (cx=23.5, cy=14.5, rx=17.0, ry=5.2 -> ~10px deep!) ---
    for y in range(9, 21):
        for x in range(6, 42):
            dx = (x - 23.5) / 17.0
            dy = (y - 14.5) / 5.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.84:
                    # Golden braided cord rim on front half, dark ink outline on back half
                    col = yl[3] if y >= 15 else ik[0]
                elif x + y < 37:
                    col = pk[1] if (x + y) % 3 == 0 else rt[1]
                else:
                    col = ik[2]
                c.set(x, y, col)

    # Subtle golden ritual circle / star lines traced on center velvet cloth
    for ang_pt in ((18, 14), (29, 14), (21, 17), (26, 17)):
        c.set(ang_pt[0], ang_pt[1], yl[2])

    # --- 3. Props on the Occult Research Table (NO people!) ---
    # (a) Left: Ornate Brass 2-Arm Candelabra with flickering flames (x=9..15, y=4..15)
    c.hline(10, 14, 15, yl[2])  # brass base
    c.vline(12, 9, 14, yl[3])  # center stem
    c.hline(10, 14, 10, yl[4])  # twin candle arms
    # Twin cream candles + warm orange/gold/white flames
    for cx_c in (10, 14):
        c.vline(cx_c, 7, 9, cr[6])
        c.set(cx_c, 6, or_[4])
        c.set(cx_c, 5, yl[5])
        c.set(cx_c, 4, wh[6])

    # (b) Center: Glowing Cyan-White Crystal Ball on Golden Claw Pedestal (x=20..27, y=6..15)
    # Ornate golden claw pedestal (x=21..26, y=13..15)
    c.hline(21, 26, 15, yl[2])
    c.hline(21, 26, 14, yl[4])
    c.set(21, 13, yl[3])
    c.set(26, 13, yl[3])
    # 7x7 Luminous Crystal Orb (x=20..26, y=7..13)
    c.fill_ellipse(23.0, 10.0, 3.4, 3.4, gl[3])
    c.fill_ellipse(22.6, 9.6, 2.5, 2.5, tl[4])
    c.fill_rect(22, 8, 23, 10, tl[5])
    c.fill_rect(21, 8, 22, 9, wh[6])  # dazzling mystic core glow!
    c.set(24, 11, gl[6])

    # (c) Front-Left & Front-Center: Spread Arcana Tarot Cards (5 fanned mini cards, y=14..18)
    tarot_positions = [
        (14, 15, rd[4]),
        (17, 16, bl[4]),
        (27, 16, yl[4]),
        (30, 15, pk[3]),
    ]
    for tx, ty, sym_c in tarot_positions:
        c.fill_rect(tx, ty, tx + 1, ty + 2, cr[6])
        c.set(tx, ty + 1, sym_c)
    # Tarot deck stack at x=16..18, y=12..14
    c.fill_rect(16, 12, 18, 14, ik[0])
    c.fill_rect(16, 12, 18, 13, pk[2])
    c.set(17, 12, yl[4])

    # (d) Right: "UMA / Mystery" Kraft File Folder & Dark Grimoire Tome (x=31..39, y=10..16)
    # Dark leather occult tome underneath (x=32..38, y=12..15)
    c.fill_rect(32, 12, 38, 15, dw[1])
    c.hline(32, 37, 12, dw[4])
    c.hline(33, 38, 14, cr[5])  # gilt pages edge
    c.set(35, 13, yl[4])  # brass clasp
    # Manilla "極秘 / UMA" file folder resting slightly angled on top (x=31..37, y=10..13)
    c.fill_rect(31, 10, 37, 12, st[4])
    c.hline(31, 36, 10, st[5])
    c.hline(32, 34, 11, rd[4])  # red "TOP SECRET" stamp!

    c.save("jp-j09-occult-club-table")


# ==============================================================================
# 9. jp-j09-film-club-camera (32x48, 2x3, Class A)
# 영화연구부 캠코더·슬레이트 (Tripod-mounted dark video camera, B&W clapperboard slate & studio work lamp)
# ==============================================================================
def gen_film_club_camera() -> None:
    c = Canvas(32, 48)
    kr = P["kuro"]
    sl = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    pv = P["pavement"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    gr = P["green"]
    cd = P["cedar"]
    dw = P["darkwood"]

    # Ground contact shadows under tripod, work lamp stand & clapperboard
    c.shadow_oval(11.0, 41.5, 8.0, 3.2, pv[0], pv[1])
    c.shadow_oval(23.5, 41.0, 6.5, 3.0, pv[0], pv[1])

    # Coiled orange studio extension cord on floor between camera tripod and lamp (x=16..26, y=38..39)
    c.hline(17, 26, 39, or_[3])
    c.hline(19, 24, 38, or_[4])

    # --- 1. Right Side Tall Studio Halogen Work Lamp on Light Stand (x=21..30, y=8..41) ---
    # Visible 3-legged black light stand base on far right (x=23..30, y=35..41)
    c.line(27, 35, 23, 40, kr[1])
    c.line(27, 35, 30, 40, kr[1])
    c.set(30, 40, kr[0])
    c.vline(27, 16, 41, kr[2])
    c.vline(27, 17, 34, sl[4])  # chrome telescoping pole
    c.set(27, 25, kr[0])  # height lock knob
    c.set(27, 41, kr[0])
    # Studio halogen floodlight head with yellow metal shell & black barn-door flaps (x=22..29, y=8..16)
    c.fill_rect(24, 9, 29, 15, yl[3])
    c.hline(25, 28, 9, yl[4])  # 3/4 top of yellow lamp housing
    c.fill_rect(22, 8, 26, 10, kr[1])  # top barn door
    c.fill_rect(22, 14, 26, 16, kr[0])  # bottom barn door
    c.vline(22, 9, 15, kr[2])
    c.fill_rect(23, 10, 25, 14, yl[5])
    c.fill_rect(23, 11, 24, 13, wh[6])  # bright studio halogen glow!

    # --- 2. Tripod-Mounted Dark Cinema Camcorder (x=3..19, y=7..43) ---
    # Fluid-head tripod legs with 3/4 depth offset:
    # Rear leg (darker, ends higher at y=39)
    c.line(11, 22, 12, 39, sl[1])
    c.set(12, 39, kr[0])
    # Left front twin-tube tripod leg (ends at y=43)
    c.line(10, 22, 4, 42, kr[1])
    c.line(11, 22, 5, 42, sl[3])
    c.fill_rect(4, 42, 5, 43, kr[0])
    # Right front tripod leg (ends at y=41)
    c.line(12, 22, 15, 40, kr[1])
    c.line(11, 23, 14, 40, sl[2])
    # Mid-level tripod spreader brace (y=32)
    c.hline(7, 14, 32, kr[2])
    # Fluid pan/tilt head + right pan handle bar (x=9..18, y=19..23)
    c.fill_rect(9, 19, 13, 22, kr[1])
    c.hline(9, 13, 19, sl[4])
    c.line(13, 20, 18, 23, kr[1])
    c.set(18, 23, kr[3])

    # Dark Prosumer Camcorder Body + Matte-Box Cinema Lens + Top Handle/Shotgun Mic (x=3..19, y=7..19)
    # Top carry handle & directional shotgun mic (x=6..15, y=7..10)
    c.hline(7, 14, 7, kr[2])
    c.hline(7, 14, 8, kr[1])
    c.vline(8, 8, 10, kr[1])
    c.vline(14, 8, 10, kr[1])
    # Fuzzy grey foam shotgun microphone projecting forward (x=4..8, y=7..8)
    c.fill_rect(4, 7, 7, 8, sl[4])
    c.hline(4, 6, 7, sl[6])
    c.set(8, 8, rd[4])  # glowing red REC tally LED!

    # Class A 3/4 Top Surface of Camera Body (x=7..15, y=10..13 -> 4px flat top!)
    c.fill_rect(7, 10, 15, 18, kr[0])
    for y in range(10, 14):
        for x in range(8, 15):
            c.set(x, y, kr[3] if x + y < 24 else kr[2])
    c.hline(8, 14, 13, kr[4])  # front top edge highlight
    c.set(13, 11, sl[5])  # mode dial
    c.set(10, 11, rd[4])  # record button

    # Camera side/front body (x=8..15, y=14..18) + battery pack at rear (x=15..16, y=13..17)
    c.fill_rect(8, 14, 14, 18, kr[2])
    c.fill_rect(15, 13, 16, 17, kr[1])
    c.set(15, 13, kr[3])

    # Protruding Square Matte-Box Lens Hood on front-left (x=3..9, y=12..18)
    c.fill_rect(3, 12, 9, 18, kr[0])
    c.hline(3, 9, 12, kr[3])  # 3/4 top of matte-box hood
    c.hline(4, 8, 13, kr[2])
    # Gleaming blue-coated glass cinema lens inside matte box (x=4..7, y=14..17)
    c.fill_rect(4, 14, 7, 17, gl[2])
    c.fill_rect(5, 14, 7, 16, gl[4])
    c.set(5, 14, wh[6])  # crisp lens reflection glint!
    c.set(6, 16, gl[5])

    # Articulated flip-out LCD monitor screen on right side (x=16..19, y=13..16)
    c.fill_rect(16, 13, 19, 16, kr[0])
    c.fill_rect(17, 14, 18, 15, bl[5])
    c.set(17, 15, gr[4])

    # --- 3. Wooden Apple-Box Crate & Iconic Black-and-White Clapperboard Slate (x=12..24, y=31..43) ---
    # Small wooden film-club apple box behind slate (x=16..24, y=33..41) — clear of lamp pole at x=27!
    c.fill_rect(16, 33, 24, 41, dw[0])
    c.fill_rect(17, 34, 23, 36, cd[5])  # 3/4 wood crate top
    c.hline(17, 23, 36, cd[6])
    c.fill_rect(17, 37, 23, 40, cd[4])
    c.hline(19, 21, 38, dw[1])  # hand slot

    # Classic B&W Movie Clapperboard Slate leaning crisply in front (x=12..22, y=31..43)
    for x in range(12, 22):
        stripe_c = wh[6] if ((x - 12) // 2) % 2 == 0 else kr[0]
        lift = 1 if x >= 17 else 0
        c.set(x, 32 - lift, stripe_c)
        c.set(x, 34, wh[6] if ((x - 11) // 2) % 2 == 0 else kr[0])
    # Brass/silver hinge plate at left (x=12..13, y=32..34)
    c.fill_rect(12, 32, 13, 34, yl[3])
    c.set(12, 33, sl[6])

    # Dark acrylic slate body with white chalk grid & scene numbers (x=12..22, y=35..43)
    c.fill_rect(12, 35, 22, 43, kr[0])
    c.stroke_rect(13, 36, 21, 42, kr[1])
    c.hline(13, 21, 38, cw[5])  # chalk divider line
    c.vline(17, 36, 38, cw[5])
    # Chalk "SCENE / TAKE" text pixel strokes
    c.hline(14, 15, 37, wh[6])
    c.set(19, 37, rd[4])
    c.set(20, 37, wh[6])
    c.hline(14, 19, 40, wh[6])
    c.hline(14, 17, 41, cw[4])

    c.save("jp-j09-film-club-camera")


# ==============================================================================
# 10. jp-j09-newspaper-club-pr (48x32, 3x2, Class B)
# 신문부 원고 편집 책상 (Layout desk with school-gazette stacks, film SLR camera, layout grid & shears)
# ==============================================================================
def gen_newspaper_club_pr() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    pv = P["pavement"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    sl = P["steel"]
    gl = P["glass"]
    md = P["midori"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]

    # Ground contact shadow
    c.shadow_rect(4, 25, 44, 29, pv[0], pv[1])

    # --- 1. Wooden Newspaper-Club Layout Desk (x=5..42, y=10..28) ---
    # Recessed rear wooden legs (darker, ending higher at y=25)
    for rlx in (9, 37):
        c.fill_rect(rlx, 22, rlx + 1, 25, dw[1])

    # Front wooden legs (x=6..8, x=39..41, y=21..28)
    for flx in (6, 39):
        c.fill_rect(flx, 21, flx + 2, 28, dw[0])
        c.vline(flx + 1, 22, 27, wd[4])

    # Front apron & twin drawers under desktop (x=8..39, y=19..22)
    c.fill_rect(8, 19, 39, 22, dw[0])
    c.hline(9, 38, 19, dw[1])  # under-lip eave shadow
    # Left & Right drawer faces with silver pulls
    for dx0, dx1 in ((10, 22), (25, 37)):
        c.fill_rect(dx0, 20, dx1, 21, wd[3])
        c.hline(dx0, dx1, 20, wd[4])
        mid_x = (dx0 + dx1) // 2
        c.hline(mid_x - 1, mid_x + 1, 21, sl[5])

    # Deep 3/4 Wooden Desktop (x=5..42, y=10..18 -> 9px flat desktop + bright front lip at y=18!)
    c.fill_rect(5, 10, 42, 18, dw[0])
    for y in range(11, 18):
        for x in range(6, 42):
            col = cd[5] if (x + y < 48) else cd[4]
            if y in (13, 16) and (x % 9 in (2, 3, 4)):
                col = cd[3]
            c.set(x, y, col)
    c.hline(6, 41, 18, cd[6])

    # --- 2. Newspaper Club Props on Desktop (NO people!) ---
    # (a) Left: Two Thick Stacks of Printed School Gazette ("校内新聞", x=7..16, y=6..16)
    # Taller rear-left stack (x=7..15, y=6..15)
    c.fill_rect(7, 6, 15, 15, cw[1])
    # 3/4 Top newspaper front page (y=6..10)
    c.fill_rect(8, 6, 14, 10, wh[6])
    c.hline(8, 14, 7, kr[2])  # bold newspaper masthead banner
    c.fill_rect(8, 8, 10, 9, cw[3])  # lead photo box
    c.hline(11, 14, 8, cw[2])  # article column lines
    c.hline(11, 14, 9, cw[2])
    # Layered 50-sheet front paper stack edges (y=11..14)
    for py in range(11, 15):
        c.hline(8, 14, py, wh[5] if py % 2 == 1 else cw[3])
    # Red "新聞" press armband draped across corner of stack (x=12..16, y=12..16)
    c.fill_rect(12, 13, 16, 15, rd[4])
    c.set(13, 14, wh[6])
    c.set(15, 14, wh[6])

    # (b) Center: Green A3 Cutting Mat + B4 Blue-Grid Paste-Up Layout Manuscript (x=17..30, y=11..17)
    c.fill_rect(17, 11, 30, 17, md[2])
    c.fill_rect(18, 12, 29, 16, md[3])
    # Crisp white B4 layout paste-up sheet (x=19..28, y=12..16)
    c.fill_rect(19, 12, 28, 16, wh[6])
    # Non-photo sky-blue layout columns, pasted photo & red editorial correction marks
    c.vline(23, 12, 16, bl[5])
    c.hline(20, 27, 13, kr[2])  # headline strip
    c.fill_rect(20, 14, 22, 15, sl[4])  # pasted B&W photo print
    c.hline(24, 27, 14, bl[4])
    c.set(25, 15, rd[4])  # red proofreader circle mark!
    c.set(26, 15, rd[4])
    # Red editing pencil + silver steel ruler beside cutting mat
    c.hline(18, 22, 17, sl[6])  # steel ruler
    c.hline(25, 29, 11, rd[4])  # red pencil
    c.set(24, 11, yl[5])

    # (c) Rear-Right: Classic Silver-and-Black 35mm Film SLR Camera & Film Canister (x=31..39, y=7..13)
    # Yellow 35mm film roll canister standing behind (x=38..39, y=8..11)
    c.fill_rect(38, 9, 39, 11, yl[4])
    c.hline(38, 39, 8, kr[2])
    # SLR Camera Body (x=31..37, y=7..12) + Protruding Prime Lens (x=32..35, y=10..13)
    c.fill_rect(31, 8, 37, 11, kr[1])
    c.hline(31, 37, 8, sl[5])  # silver top plate
    c.fill_rect(33, 7, 35, 8, sl[6])  # silver pentaprism hump!
    c.set(36, 7, sl[4])  # shutter dial
    # Black lens barrel pointing front-left with glass reflection
    c.fill_rect(32, 10, 35, 13, kr[0])
    c.fill_rect(33, 11, 34, 12, gl[4])
    c.set(33, 11, wh[6])

    # (d) Front-Right: Long Editorial Shears (Scissors) & Blue-Cap Glue Jar (x=32..40, y=14..17)
    # Shears blades pointing left, navy handle loops on right (x=32..38, y=15..17)
    c.hline(32, 35, 16, sl[6])
    c.hline(33, 35, 15, sl[4])
    c.fill_rect(36, 15, 37, 17, nv[3])
    c.set(37, 16, cd[4])
    # Small paste jar at x=39..40, y=13..15
    c.fill_rect(39, 14, 40, 15, wh[6])
    c.hline(39, 40, 13, bl[4])

    c.save("jp-j09-newspaper-club-pr")


# ==============================================================================
# Preview Sheet Builder (4x nearest-neighbor + 1x corner thumbnail)
# ==============================================================================
ITEMS = [
    ("jp-j09-clubroom-old-sofa", 3, 2, "B"),
    ("jp-j09-clubroom-bookshelf", 3, 3, "A"),
    ("jp-j09-clubroom-mini-frg", 2, 3, "A"),
    ("jp-j09-clubroom-whitebd", 3, 2, "A"),
    ("jp-j09-clubroom-door-sign", 3, 3, "A"),
    ("jp-j09-clubroom-shoe-box", 2, 2, "B"),
    ("jp-j09-club-equipment-bx", 3, 2, "B"),
    ("jp-j09-occult-club-table", 3, 2, "B"),
    ("jp-j09-film-club-camera", 2, 3, "A"),
    ("jp-j09-newspaper-club-pr", 3, 2, "B"),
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
        "J09 Japanese School Clubrooms (Bushitsu), Hideout & After-School Vibes - Batch j09_b09 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_clubroom_old_sofa()
    gen_clubroom_bookshelf()
    gen_clubroom_mini_frg()
    gen_clubroom_whitebd()
    gen_clubroom_door_sign()
    gen_clubroom_shoe_box()
    gen_club_equipment_bx()
    gen_occult_club_table()
    gen_film_club_camera()
    gen_newspaper_club_pr()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
