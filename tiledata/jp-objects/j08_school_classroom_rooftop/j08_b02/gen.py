#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J08 Japanese School Classroom, Getabako, Infirmary & Rooftop — Batch j08_b02
(현관 신발장(게타바코)·복도·계단 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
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

    def stroke_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    out = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - cx) / max(rx, 0.5)
                        ndy = (ny - cy) / max(ry, 0.5)
                        if ndx * ndx + ndy * ndy > 1.0:
                            out = True
                            break
                    if out:
                        self.set(x, y, c)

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
# Shared 3/4 Top-Plane Helper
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
    grain: bool = True,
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


# ==============================================================================
# 1. jp-j08-getabako-lockers-lg (64x48, 4x3, Class A)
# Iconic Japanese school entrance shoe locker bank (getabako) with neat grid
# of cubbies holding white uwabaki indoor shoes, loafers and one white envelope
# love-letter with red heart sticker sticking out of a cubby.
# ==============================================================================
def gen_getabako_lockers_lg() -> None:
    c = Canvas(64, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    cd = P["cedar"]
    wd = P["wood"]
    ku = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    gr = P["green"]
    pk = P["pink"]
    pv = P["pavement"]

    # Ground contact shadow beneath wide shoe locker bank
    c.fill_rect(3, 43, 61, 45, pv[0])
    c.vline(61, 9, 45, pv[0])

    # --- Class A 3/4 Steel-Wood Getabako Top Roof (6px top plane y=3..8 + bevel y=9 + overhang y=10) ---
    _draw_top_plane(
        c,
        2,
        3,
        60,
        10,
        out=st[1],
        dk=cw[2],
        md=cw[3],
        lt=cw[4],
        hi=cw[5],
        eave=st[2],
        grain=False,
    )
    # Seams dividing the 3 joined getabako locker modules across the top surface
    for sx in (21, 41):
        c.vline(sx, 4, 8, cw[2])
        c.vline(sx + 1, 4, 8, cw[5])

    # Small forgotten navy cloth uwabaki shoe-bag resting flat on top-left corner of roof (3/4 cue)
    c.fill_rect(6, 5, 12, 7, nv[3])
    c.hline(6, 11, 5, nv[4])
    c.hline(7, 12, 8, cw[2])
    c.hline(12, 14, 6, rd[4])  # red drawstring cord

    # --- Front Cabinet Outer Shell & Plinth (x=2..60, y=11..43) ---
    c.fill_rect(2, 11, 60, 43, cw[3])
    c.stroke_rect(2, 11, 60, 43, st[1])
    c.vline(3, 11, 41, cw[5])  # left side frame highlight
    c.vline(59, 11, 41, cw[2])  # right side frame shade

    # Class Header Strip (y=11..13): 3 class plates ("2-A", "2-B", "2-C")
    c.fill_rect(3, 11, 59, 13, st[2])
    for px1, px2, accent in ((7, 16, bl[4]), (27, 36, gr[4]), (46, 55, rd[4])):
        c.fill_rect(px1, 11, px2, 12, wh[6])
        c.vline(px1, 11, 12, accent)
        c.hline(px1 + 2, px2 - 1, 12, st[3])

    # Bottom recessed steel kick-plate plinth (y=41..43)
    c.fill_rect(3, 41, 59, 42, st[2])
    c.hline(3, 59, 41, st[1])
    c.hline(3, 59, 43, st[0])

    # --- 7 Columns x 4 Rows Open Shoe Cubbies (x=4..58, y=14..40) ---
    # 7 columns of 7px width + 6 vertical dividers of 1px = 55px (x=4..58)
    # 4 rows of 6px height (5px interior + 1px shelf lip):
    #   Row 0: y=14..18, shelf y=19
    #   Row 1: y=20..24, shelf y=25
    #   Row 2: y=26..30, shelf y=31
    #   Row 3: y=32..36... wait: 14..40 is 27px!
    # Let's make 4 rows of 6px interior + 3 dividers of 1px = 27px!
    #   Row 0: y=14..19 (6px), shelf y=20
    #   Row 1: y=21..26 (6px), shelf y=27
    #   Row 2: y=28..33 (6px), shelf y=34
    #   Row 3: y=35..40 (6px), bottom lip y=41
    col_xs = [4 + i * 8 for i in range(7)]  # 4, 12, 20, 28, 36, 44, 52 (each 7px wide: x..x+6)
    row_ys = [14, 21, 28, 35]  # each 6px tall: y..y+5

    # Vertical steel dividers between columns
    for dx in (11, 19, 27, 35, 43, 51):
        c.vline(dx, 14, 40, cw[4])
    # Horizontal steel shelves with tiny student name-sticker ticks
    for sy in (20, 27, 34, 40):
        if sy < 40:
            c.hline(4, 58, sy, cw[4])
        for cx in col_xs:
            # Tiny white student number/name sticker on left of each shelf lip
            if sy < 40:
                c.hline(cx + 1, cx + 2, sy, wh[6])

    def draw_uwabaki(cx: int, cy: int, toe_col: RGBA) -> None:
        """Pair of crisp white Japanese indoor canvas uwabaki shoes inside a 7x6 cubby."""
        # Left shoe (cx+1..cx+2) & right shoe (cx+4..cx+5) resting on cubby floor cy+2..cy+5
        for sx in (cx + 1, cx + 4):
            c.fill_rect(sx, cy + 2, sx + 1, cy + 5, wh[5])
            c.hline(sx, sx + 1, cy + 3, wh[6])
            c.hline(sx, sx + 1, cy + 4, toe_col)  # colored rubber toe band!
            c.hline(sx, sx + 1, cy + 5, wh[6])  # white rubber bumper tip

    def draw_loafers(cx: int, cy: int, brown: bool = True) -> None:
        """Pair of polished brown or black Haruta school loafers inside a 7x6 cubby."""
        base = wd[3] if brown else ku[2]
        mid = cd[3] if brown else ku[3]
        shine = cd[5] if brown else st[4]
        for sx in (cx + 1, cx + 4):
            c.fill_rect(sx, cy + 2, sx + 1, cy + 5, base)
            c.hline(sx, sx + 1, cy + 3, mid)
            c.set(sx, cy + 4, shine)  # leather penny-strap gloss highlight
            c.hline(sx, sx + 1, cy + 5, ku[0])  # dark sole edge

    # Layout matrix across 4 rows x 7 columns:
    # 'U_bl' = blue-band uwabaki, 'U_rd' = red-band uwabaki, 'U_gr' = green-band uwabaki
    # 'L_br' = brown loafers, 'L_bk' = black loafers, 'BAG' = shoe bag, 'EMPTY' = empty, 'LOVE' = hero love-letter cubby!
    layout = [
        ["U_bl", "L_br", "U_bl", "EMPTY", "U_rd", "L_bk", "U_bl"],
        ["L_br", "U_rd", "L_bk", "U_bl", "LOVE", "U_rd", "L_br"],
        ["U_gr", "U_gr", "L_br", "BAG", "L_br", "U_gr", "EMPTY"],
        ["L_bk", "L_br", "U_bl", "L_br", "U_bl", "L_bk", "L_br"],
    ]

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            # Recessed dark cubby interior with 3/4 floor step
            c.fill_rect(cx, ry, cx + 6, ry + 3, ku[0])
            c.fill_rect(cx, ry + 4, cx + 6, ry + 5, ku[1])
            c.vline(cx, ry, ry + 5, ku[0])

            kind = layout[r_idx][c_idx]
            if kind == "U_bl":
                draw_uwabaki(cx, ry, bl[4])
            elif kind == "U_rd":
                draw_uwabaki(cx, ry, rd[4])
            elif kind == "U_gr":
                draw_uwabaki(cx, ry, gr[4])
            elif kind == "L_br":
                draw_loafers(cx, ry, brown=True)
            elif kind == "L_bk":
                draw_loafers(cx, ry, brown=False)
            elif kind == "BAG":
                # Folded cream-and-blue cloth shoe pouch tucked inside cubby
                c.fill_rect(cx + 1, ry + 2, cx + 5, ry + 5, cr[5])
                c.hline(cx + 1, cx + 5, ry + 4, bl[4])
                c.set(cx + 3, ry + 1, rd[4])
            elif kind == "LOVE":
                # White uwabaki tucked slightly back inside cubby
                c.fill_rect(cx + 1, ry + 2, cx + 2, ry + 4, wh[5])
                c.set(cx + 1, ry + 4, rd[4])
                # HERO DETAIL: Crisp white love-letter envelope sticking prominently out over the shelf lip!
                # Envelope spans x=cx+1..cx+6 (37..42), y=ry+2..ry+7 (23..28, overhanging shelf y=27!)
                c.hline(cx + 1, cx + 6, ry + 8, st[1])  # drop shadow cast onto shelf & lower cubby top
                c.fill_rect(cx + 1, ry + 2, cx + 6, ry + 7, wh[6])
                c.hline(cx + 1, cx + 6, ry + 2, cw[4])  # top fold edge
                c.vline(cx + 6, ry + 2, ry + 7, cw[4])  # right edge shade
                # Envelope V-flap crease lines
                c.set(cx + 1, ry + 3, cw[3])
                c.set(cx + 6, ry + 3, cw[3])
                c.set(cx + 2, ry + 4, cw[3])
                c.set(cx + 5, ry + 4, cw[3])
                # Bright red-pink heart sticker sealing the envelope flap!
                c.set(cx + 3, ry + 4, rd[4])
                c.set(cx + 4, ry + 4, pk[4])
                c.hline(cx + 3, cx + 4, ry + 5, rd[3])

    c.save("jp-j08-getabako-lockers-lg")


# ==============================================================================
# 2. jp-j08-getabako-half-unit (48x48, 3x3, Class A)
# Compact wooden visitor shoe rack by school genkan lined with neatly paired
# green and tan vinyl guest slippers and small flower vase on top.
# ==============================================================================
def gen_getabako_half_unit() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gr = P["green"]
    tl = P["teal"]
    fo = P["foliage"]
    yl = P["yellow"]
    pk = P["pink"]
    rd = P["red"]
    bl = P["blue"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow under wooden visitor rack
    c.fill_rect(6, 43, 43, 45, pv[0])
    c.vline(43, 18, 44, pv[0])

    # --- Class A 3/4 Warm Cedar-Oak Top Counter (6px top plane y=14..19 + bevel y=20 + overhang y=21) ---
    _draw_top_plane(
        c,
        5,
        14,
        42,
        21,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[1],
        grain=True,
    )

    # --- Top Counter Props: White Lace Doily, Flower Vase & "来客用" Visitor Stand Plaque ---
    # 1. Standing wooden/white acrylic "来客用" (Visitors) sign on left of counter (x=9..17, y=12..17)
    c.fill_rect(9, 16, 18, 17, wd[2])  # wooden base stand + shadow
    c.fill_rect(10, 12, 17, 16, wh[6])
    c.stroke_rect(10, 12, 17, 16, wd[2])
    c.hline(11, 16, 14, ku[2])  # crisp kanji strokes "来客用"
    c.set(12, 13, rd[4])

    # 2. Small white lace doily + cobalt-and-white porcelain vase with fresh seasonal flowers (x=25..36, y=3..18)
    c.fill_ellipse(30.5, 17.0, 5.0, 1.6, wh[6])  # lace doily on counter top
    c.hline(27, 34, 18, cw[4])

    # Porcelain flower vase body (x=28..33, y=10..17)
    c.fill_ellipse(30.5, 14.0, 3.0, 3.0, wh[5])
    c.fill_rect(29, 10, 32, 12, wh[6])
    c.vline(29, 11, 16, wh[6])
    c.vline(32, 12, 16, bl[4])  # cobalt-blue porcelain glaze accent
    c.hline(29, 32, 15, bl[3])
    c.hline(29, 32, 10, cw[3])  # vase mouth rim

    # Green stems & leaves arching out of vase (y=5..10)
    c.line(30, 10, 27, 6, fo[3])
    c.line(31, 10, 31, 4, fo[4])
    c.line(31, 10, 35, 7, fo[3])
    c.set(27, 9, fo[5])
    c.set(28, 9, fo[4])
    c.set(33, 9, fo[5])
    c.set(34, 8, fo[4])

    # Bright welcoming blossoms (sunny yellow gerbera, soft pink sakura/carnation, red bud)
    # Center top yellow blossom (31, 4)
    c.fill_rect(30, 3, 32, 5, yl[5])
    c.set(31, 4, rd[4])
    # Left pink blossom (26..28, 5..7)
    c.fill_rect(26, 5, 28, 7, pk[4])
    c.set(26, 5, pk[5])
    c.set(27, 6, yl[5])
    # Right warm coral-red blossom (34..36, 6..8)
    c.fill_rect(34, 6, 36, 8, rd[4])
    c.set(34, 6, pk[5])
    c.set(35, 7, yl[5])

    # --- Front Wooden Rack Body & 3 Open Slipper Shelves (x=5..42, y=22..43) ---
    c.fill_rect(5, 22, 42, 42, cd[3])
    c.stroke_rect(5, 22, 42, 42, wd[1])
    # Left & right outer oak pillars
    c.fill_rect(6, 22, 7, 41, cd[5])
    c.fill_rect(40, 22, 41, 41, cd[3])
    # Wooden plinth feet at bottom (y=41..43)
    c.fill_rect(5, 41, 42, 43, wd[2])
    c.hline(6, 41, 41, cd[4])
    # Carve arch gap under middle of plinth so corner wooden feet stand cleanly
    c.fill_rect(10, 43, 37, 43, pv[0])

    # 3 bays x 3 shelf rows inside x=8..39, y=22..40
    # Bays: x=8..17 (10px), divider x=18, x=19..28 (10px), divider x=29, x=30..39 (10px)
    # Rows: Row 0 y=22..27 (6px), shelf y=28; Row 1 y=29..34 (6px), shelf y=35; Row 2 y=36..40 (5px)
    bay_xs = [8, 19, 30]
    shelf_rows = [(22, 27), (29, 34), (36, 40)]

    # Recessed dark wood interior
    c.fill_rect(8, 22, 39, 40, dw[1])
    for sy1, sy2 in shelf_rows:
        c.fill_rect(8, sy2 - 1, 39, sy2, wd[2])  # visible wooden shelf floor inside

    # Vertical wooden dividers & horizontal shelf fronts
    for dx in (18, 29):
        c.vline(dx, 22, 40, cd[4])
    for sy in (28, 35):
        c.hline(8, 39, sy, cd[5])

    def draw_slipper_pair(bx: int, sy2: int, kind: str) -> None:
        """Draws a neat pair of classic Japanese vinyl guest slippers (green or tan)."""
        if kind == "green":
            strap_hi, strap_md, sole = tl[4], gr[3], gr[1]
        else:
            strap_hi, strap_md, sole = cr[5], cd[5], wd[3]
        # Left slipper (bx+1..bx+4) and right slipper (bx+5..bx+8)
        for sx in (bx + 1, bx + 5):
            c.hline(sx, sx + 2, sy2, sole)  # sole heel
            c.fill_rect(sx, sy2 - 2, sx + 2, sy2 - 1, strap_md)  # arched vinyl toe strap
            c.hline(sx, sx + 1, sy2 - 2, strap_hi)  # glossy vinyl highlight
            c.set(sx + 1, sy2, dw[0])  # dark heel opening hollow

    slipper_grid = [
        ["green", "green", "green"],
        ["tan", "tan", "tan"],
        ["green", "tan", "empty"],
    ]
    for r_i, (_, sy2) in enumerate(shelf_rows):
        for b_i, bx in enumerate(bay_xs):
            k = slipper_grid[r_i][b_i]
            if k != "empty":
                draw_slipper_pair(bx, sy2, k)
            else:
                # Extra folded visitor shoe-horn & spare slipper brush box in bottom-right bay
                c.fill_rect(bx + 2, sy2 - 2, bx + 7, sy2, cr[4])
                c.hline(bx + 2, bx + 7, sy2 - 2, wh[6])

    # Long wooden shoehorn (靴べら) hanging from a small brass peg on the right side panel (x=42..43, y=24..34)
    c.set(43, 24, yl[5])  # brass hook
    c.vline(43, 25, 33, cd[5])
    c.vline(44, 30, 34, cd[4])

    c.save("jp-j08-getabako-half-unit")


# ==============================================================================
# 3. jp-j08-hallway-sink-row (64x32, 4x2, Class B)
# Long white ceramic-tiled Japanese school corridor handwashing trough with
# four chrome faucets, bars of soap hanging in orange mesh nets and mop bucket
# underneath.
# ==============================================================================
def gen_hallway_sink_row() -> None:
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    og = P["orange"]
    yl = P["yellow"]
    bl = P["blue"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Floor contact shadow across full under-trough footprint
    c.fill_rect(4, 27, 60, 29, pv[0])

    # --- 1. Under-Sink Pedestal Supports, Chrome Drain Traps & Mop Bucket (y=21..29) ---
    # Three white-tiled concrete support piers (left x=5..8, center x=30..33, right x=55..58)
    for px in (5, 30, 55):
        c.fill_rect(px, 22, px + 3, 28, cw[3])
        c.vline(px, 22, 28, st[2])
        c.vline(px + 1, 22, 27, wh[5])
        c.vline(px + 3, 22, 28, st[1])
        c.hline(px, px + 3, 28, st[1])

    # Chrome S-trap drain pipes under left & center bays (x=17..19 and x=43..45)
    for dx in (18, 43):
        c.vline(dx, 22, 25, st[4])
        c.vline(dx + 1, 22, 26, st[2])
        c.hline(dx - 1, dx + 1, 25, st[5])

    # Classic Blue Plastic School Mop Bucket tucked under right-center bay (x=45..53, y=21..29)
    c.fill_rect(45, 23, 52, 28, bl[3])
    c.vline(45, 23, 28, bl[1])
    c.vline(46, 23, 27, bl[4])
    c.vline(52, 23, 28, bl[1])
    c.hline(45, 52, 28, bl[1])
    # Bucket elliptical top rim + soapy water shimmer + white wrung mop rag draped on rim
    c.hline(45, 52, 22, bl[5])
    c.hline(46, 51, 23, gl[5])
    c.fill_rect(50, 22, 52, 25, wh[6])  # white cleaning cloth draped over bucket edge
    c.set(51, 25, cw[4])

    # --- 2. Ceramic-Tiled Backsplash Ledge (3/4 top coping y=3..6 + vertical faucet wall y=7..12) ---
    _draw_top_plane(
        c,
        3,
        3,
        60,
        7,
        out=st[2],
        dk=cw[3],
        md=cw[4],
        lt=cw[5],
        hi=wh[6],
        eave=cw[2],
        grain=False,
    )
    # Tile mortar ticks along top coping
    for tx in range(7, 59, 4):
        c.vline(tx, 4, 5, cw[3])

    # Vertical ceramic mosaic backsplash wall (x=3..60, y=7..12)
    c.fill_rect(3, 7, 60, 12, wh[6])
    c.vline(3, 7, 12, st[2])
    c.vline(60, 7, 12, st[2])
    for y in range(7, 13):
        for x in range(4, 60):
            if (x - 3) % 4 == 0 or y == 10:
                c.set(x, y, cw[3])
            elif ((x // 4) + (y // 3)) % 2 == 1:
                c.set(x, y, wh[5])

    # --- 3. Deep 3/4 Ceramic Trough Basin & Front Tiled Apron (x=3..60, y=12..22) ---
    # Outer rim outline
    c.stroke_rect(3, 12, 60, 22, st[2])
    # Back & left inner tiled trough walls visible in 3/4 (y=13..15)
    c.fill_rect(5, 13, 58, 15, cw[3])
    c.hline(5, 58, 13, cw[2])
    # Trough basin floor (y=16..18) with subtle sky-blue water puddles & 2 chrome drain grates
    c.fill_rect(5, 16, 58, 18, cw[4])
    for wx in (11, 24, 38, 51):
        c.fill_rect(wx - 2, 16, wx + 2, 18, gl[5])
        c.set(wx, 17, wh[6])  # water drip ripple under faucet!
    for gx in (18, 44):
        c.fill_rect(gx, 17, gx + 1, 18, st[1])  # drain strainer

    # Thick 3/4 ceramic-tiled rim & front apron (left rim x=4, right rim x=59, front rim y=19..22)
    c.vline(4, 12, 19, wh[6])
    c.vline(59, 12, 19, cw[3])
    # Front rim top bevel highlight (y=18..19) + vertical front tiled apron (y=20..22)
    c.hline(4, 59, 19, wh[6])
    for y in range(20, 22):
        for x in range(4, 60):
            col = wh[5] if y == 20 else cw[4]
            if (x - 3) % 4 == 0:
                col = cw[2]
            c.set(x, y, col)
    c.hline(3, 60, 22, st[2])

    # --- 4. Four Chrome School Faucets & Two Iconic Orange Mesh Soap Nets! ---
    faucet_xs = [11, 24, 39, 52]
    for fx in faucet_xs:
        # Wall flange + T-handle valve + downward chrome spout
        c.fill_rect(fx - 1, 8, fx + 1, 9, st[3])
        c.hline(fx - 1, fx + 1, 7, st[6])  # shiny chrome cross-knob top
        c.set(fx, 8, st[5])
        c.set(fx, 10, st[5])
        c.set(fx, 11, st[4])  # spout tip
        c.set(fx, 13, gl[6])  # tiny sparkling water droplet!

    # Two nostalgic Japanese school orange mesh soap nets (みかんネット石鹸) hanging at x=17 and x=45!
    for sx in (17, 45):
        c.set(sx, 8, st[3])  # wall hook
        c.vline(sx, 9, 10, og[4])  # orange mesh string
        # Mesh pouch holding lemon-yellow/cream bar soap (y=11..14)
        c.fill_rect(sx - 1, 11, sx + 1, 13, og[3])
        c.set(sx, 11, yl[5])  # soap bar peeking through mesh
        c.set(sx - 1, 12, yl[4])
        c.set(sx + 1, 12, og[4])
        c.set(sx, 13, og[4])

    c.save("jp-j08-hallway-sink-row")


# ==============================================================================
# 4. jp-j08-fire-hydrant-box (32x48, 2x3, Class A)
# Wall-mounted Japanese school corridor red metal fire hydrant cabinet with
# round red alarm bell, indicator lamp and white kanji panel.
# ==============================================================================
def gen_fire_hydrant_box() -> None:
    c = Canvas(32, 48)
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    st = P["steel"]
    yl = P["yellow"]
    og = P["orange"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Wall/floor drop shadow behind & beneath deep steel hydrant cabinet
    c.fill_rect(6, 43, 27, 45, pv[0])
    c.vline(27, 10, 44, pv[1])

    # --- Class A 3/4 Enameled Red Steel Cabinet Top (5px top plane y=7..11 + bevel y=12 + overhang y=13) ---
    _draw_top_plane(
        c,
        5,
        7,
        26,
        13,
        out=mp[1],
        dk=rd[2],
        md=rd[3],
        lt=rd[4],
        hi=rd[5],
        eave=mp[1],
        grain=False,
    )

    # Glowing Red Dome Transmitter Lamp (赤色表示灯) mounted centrally on top roof (x=14..17, y=3..8)
    c.fill_rect(13, 7, 18, 8, st[4])  # chrome mounting collar on roof
    c.hline(14, 17, 7, st[6])
    c.fill_rect(14, 4, 17, 6, rd[4])
    c.hline(15, 16, 3, rd[5])
    c.set(15, 4, yl[5])  # bright glowing amber-white lamp core!
    c.set(14, 5, rd[5])
    c.set(17, 5, rd[2])

    # --- Main Red Metal Hydrant Box Front Face (x=5..26, y=14..43) ---
    c.fill_rect(5, 14, 26, 43, rd[3])
    c.stroke_rect(5, 14, 26, 43, mp[1])
    c.vline(6, 14, 42, rd[4])  # left chamfer highlight
    c.vline(25, 14, 42, rd[2])  # right chamfer shade
    c.hline(6, 25, 42, mp[2])

    # --- Upper Alarm Panel Compartment (x=7..24, y=15..23) ---
    c.stroke_rect(7, 15, 24, 23, mp[2])
    c.hline(8, 23, 23, rd[4])

    # 1. Round Red Metal Emergency Alarm Bell (非常ベル) on left (center ~11.5, 19.0, radius 3.2)
    c.fill_ellipse(12.0, 19.5, 3.3, 3.3, mp[1])  # bell cast shadow
    c.fill_ellipse(11.5, 19.0, 3.2, 3.2, rd[3])
    c.fill_ellipse(11.0, 18.5, 2.2, 2.2, rd[4])
    c.set(10, 17, rd[5])  # bright metallic bell dome glint
    c.set(11, 19, st[6])  # central chrome gong bolt

    # 2. Manual Push-Button Alarm Window (発信機) on right (x=17..22, y=17..21)
    c.fill_rect(17, 17, 22, 21, cw[4])
    c.stroke_rect(17, 17, 22, 21, st[2])
    c.fill_rect(18, 18, 21, 20, wh[6])
    c.fill_rect(19, 19, 20, 19, rd[4])  # red push button center

    # --- Lower Fire Hose Cabinet Door (x=7..24, y=25..41) ---
    c.stroke_rect(7, 25, 24, 41, mp[1])
    c.vline(8, 26, 40, rd[4])
    c.hline(8, 23, 26, rd[4])
    # Door hinges on left outer seam
    for hy in (27, 38):
        c.vline(7, hy, hy + 1, st[4])

    # Crisp White Signage Plate ("消火栓" — 3 bold red kanji glyphs, x=9..22, y=28..33)
    c.fill_rect(9, 28, 22, 33, wh[6])
    c.hline(9, 22, 33, cw[3])
    # 3 distinct red 3x3 kanji blocks at x=10..12, x=14..16, x=18..20
    # Glyph 1 ("消")
    c.vline(10, 29, 31, rd[3])
    c.fill_rect(11, 29, 12, 31, rd[4])
    c.set(11, 30, wh[6])
    # Glyph 2 ("火")
    c.vline(15, 29, 31, rd[3])
    c.set(14, 30, rd[4])
    c.set(16, 30, rd[4])
    c.set(14, 31, rd[3])
    c.set(16, 31, rd[3])
    # Glyph 3 ("栓")
    c.vline(18, 29, 31, rd[3])
    c.hline(19, 20, 29, rd[4])
    c.hline(19, 20, 31, rd[3])
    c.set(20, 30, rd[4])

    # Recessed chrome door latch handle on right (x=21..22, y=35..38)
    c.fill_rect(21, 35, 22, 38, st[2])
    c.vline(22, 35, 38, st[6])

    # Lower ventilation louver slits on hose door (x=10..17, y=37..39)
    for ly in (37, 39):
        c.hline(10, 17, ly, mp[1])
        c.hline(10, 17, ly + 1, rd[4])

    c.save("jp-j08-fire-hydrant-box")


# ==============================================================================
# 5. jp-j08-trophy-case-hall (48x48, 3x3, Class A)
# Tall oak-and-glass school entrance display cabinet glittering with golden
# championship cups, red-gold club pennant banner and framed awards.
# ==============================================================================
def gen_trophy_case_hall() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    nv = P["navy"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    mp = P["maple"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow
    c.fill_rect(4, 43, 45, 45, pv[0])
    c.vline(45, 8, 44, pv[0])

    # --- Class A 3/4 Oak Crown Top (6px top plane y=3..8 + bevel y=9 + overhang y=10) ---
    _draw_top_plane(
        c,
        3,
        3,
        44,
        10,
        out=dw[1],
        dk=wd[4],
        md=cd[3],
        lt=cd[4],
        hi=cd[6],
        eave=dw[2],
        grain=True,
    )

    # Outer oak cabinet frame & lower wooden drawer base (x=4..43, y=11..43)
    c.fill_rect(4, 11, 43, 43, wd[3])
    c.stroke_rect(4, 11, 43, 43, dw[1])
    # Left & right vertical oak stiles
    c.vline(5, 11, 42, cd[4])
    c.vline(6, 11, 36, wd[3])
    c.vline(41, 11, 36, wd[3])
    c.vline(42, 11, 42, wd[2])

    # Lower oak storage drawers base (y=37..43)
    c.hline(5, 42, 37, cd[5])
    c.fill_rect(6, 38, 22, 41, wd[3])
    c.stroke_rect(6, 38, 22, 41, dw[2])
    c.hline(13, 15, 39, yl[4])  # left brass drawer pull
    c.fill_rect(25, 38, 41, 41, wd[3])
    c.stroke_rect(25, 38, 41, 41, dw[2])
    c.hline(32, 34, 39, yl[4])  # right brass drawer pull
    c.hline(4, 43, 43, dw[0])

    # --- Glass Showcase Interior (x=7..40, y=11..36) ---
    # Deep velvet-navy & dark mahogany interior backing so gold trophies gleam!
    c.fill_rect(7, 11, 40, 36, nv[0])
    c.hline(7, 40, 11, dw[0])
    c.vline(7, 11, 36, dw[1])
    # Subtle warm spotlight wash on upper & lower shelf backings
    c.fill_rect(9, 12, 38, 21, nv[1])
    c.fill_rect(9, 25, 38, 34, nv[1])

    # Middle display shelf (y=23..24: glass/oak shelf with 3/4 depth) & bottom shelf floor (y=35..36)
    c.hline(7, 40, 22, gl[4])
    c.hline(7, 40, 23, cd[5])
    c.hline(7, 40, 24, dw[1])
    c.hline(7, 40, 35, cd[4])
    c.hline(7, 40, 36, wd[2])

    # --- UPPER SHELF EXHIBITS (y=12..22) ---
    # 1. Left: Crimson & Gold Championship Pennant Flag (優勝旗, x=9..16, y=13..22)
    c.hline(9, 16, 13, yl[4])  # golden crossbar rod
    # Crimson banner with gold crest & golden bottom fringe tassels
    c.fill_rect(10, 14, 15, 20, rd[3])
    c.vline(10, 14, 20, rd[4])
    c.vline(15, 14, 20, mp[2])
    c.fill_rect(12, 16, 13, 17, yl[5])  # golden school crest embroidered in center
    c.hline(10, 15, 21, yl[5])  # gold fringe tassels!

    # 2. Center: Grand Golden Championship Trophy Cup (優勝カップ, x=19..28, y=12..22)
    # Red-and-white celebratory pennant ribbons (紅白ペナント) hanging from left handle!
    c.vline(18, 15, 20, rd[4])
    c.vline(19, 16, 21, wh[6])
    # Twin curved gold handles (x=19 and x=28, y=14..16)
    c.vline(19, 14, 16, yl[4])
    c.vline(28, 14, 16, yl[3])
    # Gleaming gold cup bowl (x=21..26, y=13..17)
    c.hline(21, 26, 13, yl[5])  # rim highlight
    c.fill_rect(21, 14, 26, 17, yl[4])
    c.vline(22, 14, 16, yl[5])
    c.set(22, 14, wh[6])  # brilliant specular sparkle!
    c.vline(26, 14, 17, og[3])  # warm gold shadow side
    # Stem & mahogany pedestal base (y=18..22)
    c.fill_rect(23, 18, 24, 19, yl[4])
    c.hline(22, 25, 20, yl[5])
    c.fill_rect(21, 21, 26, 22, dw[2])
    c.set(23, 21, yl[5])  # tiny gold nameplate on pedestal

    # 3. Right: Framed Championship Certificate (表彰状, x=31..38, y=14..22)
    c.fill_rect(31, 14, 38, 22, og[3])  # golden wood frame
    c.hline(31, 38, 14, yl[4])
    c.fill_rect(32, 15, 37, 21, cr[6])  # cream parchment certificate
    c.vline(36, 16, 19, cw[3])  # vertical Japanese calligraphy columns
    c.vline(34, 16, 20, cw[3])
    c.set(33, 20, rd[4])  # red vermilion hanko stamp!

    # --- LOWER SHELF EXHIBITS (y=25..34) ---
    # 1. Left: Silver Runner-Up Trophy Cup (準優勝カップ, x=10..15, y=27..34)
    c.hline(10, 15, 28, cw[5])
    c.fill_rect(11, 27, 14, 30, cw[4])
    c.set(11, 27, wh[6])
    c.vline(12, 31, 32, cw[4])
    c.fill_rect(11, 33, 14, 34, dw[2])

    # 2. Center: Mahogany & Gold Championship Shield Plaque (優勝楯, x=18..25, y=26..34)
    c.fill_rect(19, 26, 24, 34, wd[3])
    c.hline(20, 23, 25, cd[4])
    c.vline(19, 26, 34, cd[4])
    c.vline(24, 26, 34, dw[2])
    # Golden laurel-and-wings shield emblem in center
    c.fill_rect(20, 28, 23, 31, yl[4])
    c.fill_rect(21, 29, 22, 30, yl[5])
    c.set(21, 28, wh[6])

    # 3. Right: Bronze/Gold Figurine Trophy + Commemorative Koshien Baseball on Stand (x=28..38, y=27..34)
    # Tall slim gold column trophy (x=29..31, y=26..34)
    c.set(30, 26, wh[6])
    c.vline(30, 27, 31, yl[5])
    c.vline(29, 29, 32, yl[4])
    c.fill_rect(29, 33, 31, 34, dw[2])
    # Commemorative white baseball on pedestal (x=34..37, y=30..34)
    c.fill_rect(35, 30, 37, 32, wh[6])
    c.set(36, 31, rd[4])  # red baseball seam stitch!
    c.hline(35, 37, 33, dw[3])
    c.hline(34, 38, 34, dw[2])

    # --- Sliding Glass Door Mullion Seam & Crisp Diagonal Glass Glints ---
    c.vline(24, 11, 36, gl[4])
    c.set(24, 24, st[6])  # tiny chrome keyhole lock at center of sliding glass doors
    # Subtle glass reflection streaks at top-left & lower-right corners
    c.line(8, 12, 11, 15, gl[6])
    c.line(8, 14, 9, 15, wh[6])
    c.line(36, 26, 39, 29, gl[6])

    c.save("jp-j08-trophy-case-hall")


# ==============================================================================
# 6. jp-j08-umbrella-stand-sch (32x32, 2x2, Class B)
# Grid steel school entrance umbrella rack packed full of clear plastic vinyl
# umbrellas, bright yellow student umbrellas and navy folding umbrellas.
# ==============================================================================
def gen_umbrella_stand_sch() -> None:
    c = Canvas(32, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    yl = P["yellow"]
    og = P["orange"]
    nv = P["navy"]
    bl = P["blue"]
    cd = P["cedar"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.fill_rect(5, 27, 27, 29, pv[0])

    # --- 1. Rear Rim of 3/4 Steel Grid Stand & Drip Tray Base ---
    # Drip pan bottom tray (x=5..26, y=25..28)
    c.fill_rect(5, 25, 26, 28, st[3])
    c.stroke_rect(5, 25, 26, 28, st[1])
    c.hline(6, 25, 25, gl[3])  # dark rainwater sheen in drip tray
    c.hline(6, 25, 26, st[5])  # front lip highlight of steel drip pan

    # Rear top rail of steel umbrella grid (y=12) + dark grid recess (y=13..16)
    c.hline(5, 26, 12, st[3])
    c.fill_rect(6, 13, 25, 24, ku[1])

    # --- 2. Packed Umbrellas Standing in Grid Slots (Back Row & Front Row!) ---
    # Back-left (x=7..9): Clear plastic vinyl umbrella #1 (white curved J-handle facing left)
    c.hline(6, 8, 4, wh[6])
    c.vline(6, 4, 6, wh[5])  # J-hook tip
    c.vline(8, 5, 8, wh[6])  # handle stem
    c.fill_rect(7, 9, 9, 24, gl[5])
    c.vline(7, 9, 24, gl[6])  # crisp clear vinyl highlight
    c.vline(9, 9, 24, cw[3])
    c.hline(7, 9, 18, wh[6])  # snap strap

    # Back-center-left (x=11..13): Bright Yellow Student Umbrella #1
    c.hline(11, 13, 3, yl[5])
    c.vline(13, 3, 5, yl[4])
    c.vline(11, 4, 7, yl[5])
    c.fill_rect(10, 8, 13, 24, yl[4])
    c.vline(11, 8, 24, yl[5])
    c.vline(13, 8, 24, og[3])
    c.hline(10, 13, 19, wh[6])  # white student name-tag band!

    # Back-center-right (x=15..17): Classic Navy School Umbrella (wooden J-handle)
    c.hline(15, 17, 4, cd[5])
    c.vline(17, 4, 6, cd[4])
    c.vline(15, 5, 8, st[4])
    c.fill_rect(14, 9, 17, 24, nv[2])
    c.vline(15, 9, 24, nv[4])
    c.hline(14, 17, 18, nv[5])

    # Back-right (x=19..21): Clear plastic vinyl umbrella #2 (white J-handle)
    c.hline(19, 21, 5, wh[6])
    c.vline(21, 5, 7, cw[4])
    c.vline(19, 6, 9, wh[6])
    c.fill_rect(18, 10, 21, 24, gl[6])
    c.vline(18, 10, 24, wh[6])
    c.vline(21, 10, 24, gl[4])

    # Front-left slot (x=8..10): Compact Navy Folding Umbrella #1 (折りたたみ傘 — flat cap handle at y=10)
    c.fill_rect(8, 10, 10, 11, ku[2])
    c.hline(8, 10, 10, st[5])  # flat cylindrical folding-umbrella knob
    c.fill_rect(8, 12, 10, 24, nv[3])
    c.vline(8, 12, 24, nv[4])
    c.set(11, 12, bl[5])  # wrist strap loop!

    # Front-center slot (x=13..15): Bright Yellow Student Umbrella #2 (tilted slightly, J-handle at y=6)
    c.hline(13, 15, 6, yl[5])
    c.vline(15, 6, 8, og[4])
    c.vline(13, 7, 10, yl[5])
    c.fill_rect(13, 11, 15, 24, yl[4])
    c.vline(13, 11, 24, yl[5])
    c.hline(13, 15, 20, yl[3])

    # Front-right slot (x=22..24): Compact Navy Folding Umbrella #2 + Clear Vinyl #3
    c.fill_rect(22, 9, 24, 10, nv[4])
    c.hline(22, 24, 9, bl[5])  # folding umbrella cap
    c.fill_rect(22, 11, 24, 24, nv[2])
    c.vline(22, 11, 24, nv[4])
    c.hline(22, 24, 19, bl[4])

    # --- 3. Foreground 3/4 Steel Grid Frame Bars Overlapping the Umbrella Shafts! ---
    # Left & right side top rim bars (y=12..16)
    c.vline(5, 12, 25, st[1])
    c.vline(6, 13, 25, st[5])
    c.vline(25, 13, 25, st[4])
    c.vline(26, 12, 25, st[1])

    # Internal 3/4 grid cross-bars at y=14 & front top bar at y=16..17
    c.hline(6, 25, 14, st[4])
    for gx in (11, 16, 21):
        c.vline(gx, 12, 16, st[4])

    # Front horizontal top rail (y=16..17) + mid horizontal retaining bar (y=21)
    c.hline(5, 26, 16, st[6])
    c.hline(5, 26, 17, st[2])
    c.hline(6, 25, 21, st[4])
    c.hline(6, 25, 22, st[1])
    # Center front vertical steel divider post
    c.vline(16, 17, 25, st[4])

    # Tiny silver "傘立て" plate on front center rail (x=14..18, y=16..18)
    c.fill_rect(14, 16, 18, 18, wh[6])
    c.hline(15, 17, 17, bl[3])

    c.save("jp-j08-umbrella-stand-sch")


# ==============================================================================
# 7. jp-j08-hallway-bench-wood (48x32, 3x2, Class B)
# Classic slatted oak Japanese school hallway waiting bench with steel legs
# and a folded school newspaper resting on one end.
# ==============================================================================
def gen_hallway_bench_wood() -> None:
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    bl = P["blue"]
    fo = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadow connecting front & rear steel bench legs
    c.fill_rect(5, 25, 43, 28, pv[0])

    # --- 1. Rear Steel Tube Legs (depth-offset higher & darker: y=19..24) ---
    for rx in (8, 24, 39):
        c.vline(rx, 19, 23, st[1])
        c.vline(rx + 1, 19, 23, st[2])
        c.hline(rx, rx + 1, 24, ku[1])  # black rubber foot cap

    # Under-seat longitudinal steel frame rail & side stretchers (y=19..20)
    c.fill_rect(6, 19, 41, 20, st[2])
    c.hline(6, 41, 19, st[1])

    # Front Steel Tube Legs (brighter cylinder shading reaching y=27)
    for fx in (6, 23, 39):
        c.vline(fx, 19, 26, st[1])
        c.vline(fx + 1, 19, 26, st[5])
        c.vline(fx + 2, 19, 26, st[3])
        c.hline(fx, fx + 2, 27, ku[1])  # front black rubber foot cap

    # Lower horizontal steel footrest/brace bar between legs (y=23)
    c.hline(8, 39, 23, st[3])
    c.hline(8, 39, 24, st[1])

    # --- 2. Deep 3/4 Slatted Warm Oak Bench Seat (x=3..44, y=9..18: 10px thick 3/4 seat!) ---
    # Outer wooden end-battens framing left (x=3..5) and right (x=42..44) of the 3 oak slats
    c.fill_rect(3, 9, 44, 18, wd[1])

    # Three distinct horizontal oak planks in 3/4 view:
    #   Slat 1 (back):   y=10..11
    #   Gap 1:           y=12 (dark slat gap showing depth!)
    #   Slat 2 (middle): y=13..14
    #   Gap 2:           y=15
    #   Slat 3 (front):  y=16..17 + bright front bevel y=17 & underside lip y=18
    slat_rows = [(10, 11), (13, 14), (16, 17)]
    for s_idx, (sy1, sy2) in enumerate(slat_rows):
        for y in range(sy1, sy2 + 1):
            for x in range(4, 44):
                col = cd[5] if (x + s_idx * 4 < 34) else cd[4]
                if y == sy1 and s_idx == 0:
                    col = cd[6]
                elif (x + y * 7) % 11 == 0:
                    col = cd[3]  # subtle natural oak wood grain fleck
                c.set(x, y, col)
        # Screw bolt dots near left, center, and right steel frame brackets
        for bx in (7, 24, 40):
            c.set(bx, sy2, wd[2])

    # Crisp 1px slat shadow gaps at y=12 and y=15
    c.hline(4, 43, 12, wd[1])
    c.hline(4, 43, 15, wd[1])

    # Left & right solid oak end-cap trim strips + bright front seat-edge bevel!
    c.vline(4, 10, 17, cd[6])
    c.vline(43, 10, 17, cd[3])
    c.hline(4, 42, 17, cd[6])  # crisp 1px illuminated front oak bevel
    c.hline(3, 44, 18, wd[1])  # 1px seat overhang shadow lip

    # --- 3. Folded School Newspaper ("学校新聞") Resting on Right End of Bench (x=29..39, y=10..16) ---
    # Subtle 1px drop shadow onto oak slats
    c.hline(30, 40, 16, wd[2])
    c.vline(40, 11, 16, wd[2])

    # Bottom folded page edge peeking out (offset 1px right/down for layered paper realism)
    c.fill_rect(30, 11, 39, 15, cw[4])
    # Top folded front page of school newspaper (x=29..38, y=10..15)
    c.fill_rect(29, 10, 38, 15, wh[6])
    c.hline(29, 38, 15, cw[4])  # front fold crease

    # Blue school newspaper masthead banner + tiny campus photo & headline columns!
    c.hline(30, 37, 11, nv[3])
    # Tiny 3x2 campus tree/building photo box on left of page
    c.fill_rect(30, 12, 32, 13, bl[5])
    c.hline(30, 32, 13, fo[4])
    # Crisp miniature grey text lines on right column
    c.hline(34, 37, 12, cw[2])
    c.hline(34, 36, 13, cw[3])
    c.hline(30, 37, 14, cw[3])

    c.save("jp-j08-hallway-bench-wood")


# ==============================================================================
# 8. jp-j08-wall-speaker-clock (32x32, 2x2, Class A)
# Wall-mounted square cream school PA announcement speaker grille paired beside
# a round white-faced classroom corridor clock.
# ==============================================================================
def gen_wall_speaker_clock() -> None:
    c = Canvas(32, 32)
    cr = P["cream"]
    kn = P["kinari"]
    wd = P["wood"]
    st = P["steel"]
    ku = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    pv = P["pavement"]

    # --- 1. Left Unit: Boxy Cream-Ivory School PA Announcement Speaker (x=3..15, y=5..24) ---
    # Wall drop shadow under & right of PA speaker box
    c.fill_rect(4, 25, 16, 26, pv[1])
    c.vline(16, 8, 25, pv[1])

    # Class A 3/4 Speaker Cabinet Top Surface (4px flat top y=5..8 + bevel y=9 + overhang y=10)
    # Note: slight classic Japanese school angled-front PA baffle look via clean 5px top depth
    _draw_top_plane(
        c,
        3,
        5,
        15,
        10,
        out=cr[0],
        dk=cr[3],
        md=cr[4],
        lt=cr[5],
        hi=cr[6],
        eave=cr[1],
        grain=False,
    )

    # Front face of cream PA speaker box (x=3..15, y=11..24)
    c.fill_rect(3, 11, 15, 24, cr[5])
    c.stroke_rect(3, 11, 15, 24, cr[0])
    c.vline(4, 11, 23, cr[6])  # left bevel highlight
    c.vline(14, 11, 23, cr[3])  # right shade
    c.hline(4, 14, 23, cr[3])

    # Recessed dark acoustic grille cloth mesh (x=5..13, y=12..20)
    c.stroke_rect(5, 12, 13, 20, cr[2])
    for y in range(13, 20):
        for x in range(6, 13):
            # Woven dark brown-grey acoustic mesh texture showing faint round speaker cone behind!
            dist2 = (x - 9) ** 2 + (y - 16) ** 2
            if dist2 <= 5:
                col = ku[1] if (x + y) % 2 == 0 else ku[2]
            else:
                col = ku[2] if (x + y) % 2 == 0 else st[2]
            c.set(x, y, col)

    # Tiny golden "Victor / TOA" school PA emblem badge centered below grille (x=8..10, y=22)
    c.hline(8, 10, 22, yl[4])
    c.set(9, 22, yl[5])

    # --- 2. Right Unit: Round White-Faced Classroom Corridor Clock (x=18..29, y=7..22) ---
    # Wall drop shadow under bottom-right curve of round clock
    c.fill_ellipse(24.5, 16.8, 5.6, 5.6, pv[1])

    # Seamless 3/4 Cylindrical Clock Housing: extrude circle (rx=5.5, ry=5.2) from cy=12.5 (rear) to cy=15.5 (front)
    for cy_step in (12.5, 13.5, 14.5):
        c.fill_ellipse(23.5, cy_step, 5.5, 5.2, st[1])
    for cy_step in (12.8, 13.8):
        c.fill_ellipse(23.5, cy_step, 4.7, 4.4, st[5])
    # Top-left bright metallic highlight along curved 3/4 cylinder top rim
    c.hline(21, 25, 8, st[6])
    c.set(20, 9, st[6])
    c.set(27, 9, st[3])
    c.set(28, 10, st[3])

    # Circular front clock bezel & crisp white dial face (center=(23.5, 15.5), radius=5.5)
    c.fill_ellipse(23.5, 15.5, 5.5, 5.3, st[1])  # outer dark metal bezel outline
    c.fill_ellipse(23.5, 15.5, 4.7, 4.5, st[4])  # brushed silver bezel ring
    c.fill_ellipse(23.5, 15.7, 3.9, 3.8, wh[6])  # bright white clock face
    # Inner top shadow cast by bezel onto upper dial edge
    c.hline(21, 26, 12, cw[3])

    # 12, 3, 6, 9 o'clock hour markers
    c.set(23, 13, ku[1])  # 12
    c.set(27, 16, ku[1])  # 3
    c.set(23, 19, ku[1])  # 6
    c.set(20, 16, ku[1])  # 9

    # Clock hands + red second hand
    c.set(23, 16, ku[0])  # center arbor pin
    c.line(23, 16, 21, 15, ku[0])  # short hour hand
    c.line(23, 16, 25, 14, ku[0])  # long minute hand
    c.line(23, 17, 24, 18, rd[4])  # red second hand
    c.set(21, 14, P["glass"][6])

    c.save("jp-j08-wall-speaker-clock")


# ==============================================================================
# 9. jp-j08-classroom-door-sign (48x48, 3x3, Class A)
# Japanese school sliding wooden-glass classroom door slid open with overhanging
# horizontal classroom plate sign ("2-A") above. Open walkthrough, NO people.
# ==============================================================================
def gen_classroom_door_sign() -> None:
    c = Canvas(48, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    gl = P["glass"]
    st = P["steel"]
    nv = P["navy"]
    bl = P["blue"]
    ku = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow under doorframe jambs & slid-open left door (center walkthrough clean)
    c.fill_rect(3, 44, 25, 45, pv[0])
    c.fill_rect(40, 44, 45, 45, pv[0])
    c.vline(45, 8, 45, pv[0])

    # --- Class A 3/4 Wooden Doorway Wall Header / Lintel (5px top plane y=3..7 + bevel y=8 + overhang y=9) ---
    _draw_top_plane(
        c,
        3,
        3,
        44,
        9,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[1],
        grain=True,
    )

    # Left & Right Full-Height Oak Doorframe Posts (x=3..5 and x=41..44, y=10..44)
    c.fill_rect(3, 10, 5, 44, cd[4])
    c.vline(3, 10, 44, wd[1])
    c.vline(4, 10, 43, cd[5])
    c.vline(5, 10, 43, wd[2])

    c.fill_rect(41, 10, 44, 44, cd[3])
    c.vline(41, 10, 43, wd[1])
    c.vline(42, 10, 43, cd[4])
    c.vline(44, 10, 44, wd[1])

    # --- Upper Classroom Transom Window (欄間窓, x=6..40, y=10..16) ---
    c.fill_rect(6, 10, 40, 15, gl[2])
    c.hline(6, 40, 10, wd[1])
    for x in range(7, 40):
        for y in range(11, 15):
            col = gl[4] if ((x + y) % 7 != 0) else gl[5]
            c.set(x, y, col)
    # Center wooden transom divider stile + glass reflection streaks
    c.vline(23, 10, 15, cd[4])
    c.vline(24, 10, 15, wd[2])
    c.line(10, 11, 13, 14, gl[6])
    c.line(27, 11, 30, 14, gl[6])

    # Horizontal sliding door track rail beam separating transom and doorway (x=6..40, y=16..18)
    c.hline(6, 40, 16, wd[1])
    c.hline(6, 40, 17, cd[5])
    c.hline(6, 40, 18, st[3])  # upper aluminum roller track

    # --- Right Half: Open Unmanned Walkthrough Passageway into Classroom (x=24..40, y=19..43) ---
    # Deep interior classroom shadow at top transitioning smoothly to sunlit oak classroom floorboards below!
    c.fill_rect(24, 19, 40, 27, ku[0])
    c.fill_rect(24, 28, 40, 34, ku[1])
    # Faint warm interior classroom wall/wainscoting hint in background (ZERO people!)
    c.fill_rect(26, 23, 39, 29, dw[1])
    c.hline(26, 39, 29, dw[2])
    # Warm interior classroom wooden floor planks visible inside open doorway (y=35..42)
    for y in range(35, 43):
        base_col = fw[1] if y < 38 else (fw[2] if y < 41 else fw[3])
        c.hline(24, 40, y, base_col)
        if y in (37, 40):
            c.hline(24, 40, y, dw[2])  # horizontal floorboard seam
    # Doorframe inner shadow cast diagonally across threshold floor
    c.fill_rect(38, 35, 40, 42, dw[1])

    # Flush aluminum floor sliding groove sill across full doorway threshold (x=6..40, y=43..44)
    c.hline(6, 40, 43, st[5])
    c.hline(6, 40, 44, st[2])

    # --- Left Half: Wooden-and-Glass Sliding Classroom Door Slid Open (引き戸, x=6..24, y=19..43) ---
    # Cast 1px drop shadow from door's leading right stile onto open interior
    c.vline(25, 19, 42, ku[0])

    c.fill_rect(6, 19, 24, 42, cd[4])
    c.stroke_rect(6, 19, 24, 42, wd[1])
    c.vline(7, 20, 41, cd[5])  # illuminated left wooden stile
    c.vline(23, 20, 41, cd[5])  # leading right stile highlight

    # Upper glazed window panel inside sliding door (x=9..20, y=21..31)
    c.stroke_rect(9, 21, 20, 31, wd[2])
    for y in range(22, 31):
        for x in range(10, 20):
            col = gl[4] if y < 26 else gl[5]
            # Subtle wire-glass grid hint every 3px
            if (x - 10) % 3 == 2 and (y - 22) % 3 == 2:
                col = gl[3]
            c.set(x, y, col)
    # Bright diagonal glass reflection streak on door window
    c.line(11, 23, 16, 28, wh[6])
    c.line(13, 23, 18, 28, gl[6])

    # Recessed oval metal sliding-door finger pull (引手) on right stile (x=22, y=30..33)
    c.fill_rect(21, 30, 22, 33, st[2])
    c.vline(22, 30, 33, st[5])
    c.vline(21, 31, 32, ku[1])

    # Lower wooden kick panel with recessed bevel & ventilation louver slats (x=9..20, y=33..40)
    c.stroke_rect(9, 33, 20, 40, wd[2])
    c.fill_rect(10, 34, 19, 39, cd[3])
    c.hline(10, 19, 34, cd[5])
    for ly in (36, 38):
        c.hline(11, 18, ly, wd[1])
        c.hline(11, 18, ly + 1, cd[5])

    # --- Overhanging Horizontal Classroom Plate Sign ("2-A", x=27..45, y=10..19) ---
    # Protruding corridor sign bracket bolted to upper-right doorframe post!
    c.fill_rect(42, 11, 45, 18, st[2])  # steel mounting flange
    c.vline(43, 11, 18, st[5])
    # Drop shadow behind sign onto transom/post
    c.hline(28, 43, 20, ku[0])
    # Sign 3/4 top edge (2px thickness y=10..11) + crisp white & navy front plate (x=27..42, y=11..19)
    c.fill_rect(27, 10, 42, 11, nv[4])
    c.hline(27, 42, 10, nv[1])
    c.fill_rect(27, 11, 42, 19, wh[6])
    c.stroke_rect(27, 11, 42, 19, nv[2])

    # Crisp legible 3x5 pixel lettering "2-A" surrounded by 1px pure white margin (y=13..17):
    # '2' at x=29..31, y=13..17:
    c.hline(29, 31, 13, nv[1])
    c.set(31, 14, nv[1])
    c.hline(29, 31, 15, nv[1])
    c.set(29, 16, nv[1])
    c.hline(29, 31, 17, nv[1])

    # '-' hyphen at x=33..35, y=15:
    c.hline(33, 35, 15, bl[3])

    # 'A' at x=37..39, y=13..17:
    c.set(38, 13, nv[1])
    c.vline(37, 14, 17, nv[1])
    c.vline(39, 14, 17, nv[1])
    c.set(38, 15, nv[1])

    c.save("jp-j08-classroom-door-sign")


# ==============================================================================
# 10. jp-j08-stair-mirror-sign (32x48, 2x3, Class A)
# School stairwell landing wall mirror flanked by a colorful student-drawn
# safety poster sign reading 'walk in halls' and fire escape map.
# ==============================================================================
def gen_stair_mirror_sign() -> None:
    c = Canvas(32, 48)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    gl = P["glass"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    yl = P["yellow"]
    og = P["orange"]
    rd = P["red"]
    gr = P["green"]
    bl = P["blue"]
    st = P["steel"]
    pv = P["pavement"]

    # --- 1. Left Side: Tall Boxed Oak Stairwell Landing Mirror (姿見鏡, x=3..16, y=4..43) ---
    # Wall & floor drop shadow under deep boxed wooden mirror frame
    c.fill_rect(4, 43, 17, 45, pv[0])
    c.vline(17, 8, 44, pv[1])

    # Class A 3/4 Wooden Mirror Hood / Top Plane (5px top plane y=4..8 + bevel y=9 + overhang y=10)
    _draw_top_plane(
        c,
        3,
        4,
        16,
        10,
        out=wd[1],
        dk=cd[3],
        md=cd[4],
        lt=cd[5],
        hi=cd[6],
        eave=wd[1],
        grain=True,
    )

    # Outer oak mirror frame & protruding bottom wooden sill (x=3..16, y=11..43)
    c.fill_rect(3, 11, 16, 41, cd[4])
    c.stroke_rect(3, 11, 16, 41, wd[1])
    c.vline(4, 11, 40, cd[5])
    c.vline(15, 11, 40, cd[3])

    # Protruding 3/4 bottom wooden ledge of mirror (x=2..17, y=41..43)
    c.fill_rect(2, 41, 17, 43, cd[4])
    c.stroke_rect(2, 41, 17, 43, wd[1])
    c.hline(3, 16, 41, cd[6])

    # Full-length crisp reflective mirror glass (x=5..14, y=12..39) — ZERO reflected people!
    c.stroke_rect(5, 12, 14, 39, wd[2])
    for y in range(13, 39):
        for x in range(6, 14):
            # Smooth vertical sky-glass reflection gradient + architectural window-light band
            if y < 20:
                col = gl[5]
            elif y < 30:
                col = gl[6]
            else:
                col = cw[4]
            c.set(x, y, col)
    # Inner bevel shadow at top & left of recessed mirror glass
    c.hline(6, 13, 13, gl[3])
    c.vline(6, 13, 38, gl[4])
    # Crisp diagonal white specular mirror reflection bands
    c.line(7, 16, 13, 22, wh[6])
    c.line(7, 17, 12, 22, wh[6])
    c.line(8, 25, 13, 30, wh[6])
    c.line(6, 31, 10, 35, gl[5])

    # --- 2. Right Top: Framed Student Safety Poster ("廊下は歩こう" — Walk in Halls, x=19..29, y=7..25) ---
    # Wall drop shadow
    c.fill_rect(20, 25, 30, 26, pv[1])
    c.vline(30, 9, 26, pv[1])

    # 3px 3/4 wooden backing top edge (y=7..9) + bright student poster front (y=10..25)
    c.fill_rect(19, 7, 29, 9, cd[5])
    c.hline(19, 29, 7, wd[1])
    c.hline(20, 28, 8, cd[6])
    c.fill_rect(19, 10, 29, 25, yl[5])  # cheerful bright yellow poster paper
    c.stroke_rect(19, 10, 29, 25, wd[2])

    # Bold red safety header strip across top of poster (y=11..12)
    c.fill_rect(20, 11, 28, 12, rd[4])
    c.set(20, 10, rd[4])  # corner magnet/pin
    c.set(28, 10, bl[4])

    # Vertical black/red slogan calligraphy column on right ("廊下は歩こう" strokes, x=26..27, y=14..23)
    for sy in range(14, 24, 2):
        c.hline(26, 27, sy, P["kuro"][1])

    # Cute student-drawn safety graphic on left (x=21..24, y=14..23) — ZERO people!
    # Iconic white-and-blue school uwabaki indoor shoe with green safety checkmark / caution emblem!
    # Green safety circle badge (x=21..24, y=14..17)
    c.fill_rect(21, 14, 24, 17, gr[4])
    c.hline(22, 23, 15, wh[6])  # safety cross / check highlight
    c.vline(22, 15, 16, wh[6])
    # Crisp white uwabaki shoe icon below (x=21..24, y=19..22)
    c.fill_rect(21, 20, 24, 22, wh[6])
    c.vline(21, 19, 22, cw[4])
    c.vline(24, 20, 22, bl[4])  # blue uwabaki toe band!
    c.hline(21, 24, 23, og[4])  # floor underline

    # --- 3. Right Bottom: Framed Fire Escape Route Map (避難経路図, x=19..29, y=28..41) ---
    c.fill_rect(20, 41, 30, 42, pv[1])
    c.vline(30, 30, 42, pv[1])

    # 3/4 aluminum/plastic frame top bevel (y=28..29) + crisp white schematic map face (y=30..41)
    c.fill_rect(19, 28, 29, 29, st[5])
    c.hline(19, 29, 28, st[2])
    c.fill_rect(19, 30, 29, 41, wh[6])
    c.stroke_rect(19, 30, 29, 41, st[2])

    # Emerald-green emergency exit header bar (非常口 / 避難経路, y=31..32)
    c.fill_rect(20, 31, 28, 32, gr[3])
    c.set(21, 31, wh[6])

    # Crisp miniature school floorplan rooms + bright red "You Are Here" dot & green evacuation arrow!
    c.fill_rect(21, 34, 23, 36, cw[4])  # classroom block 1
    c.fill_rect(25, 34, 27, 36, cw[4])  # classroom block 2
    c.set(22, 38, rd[4])  # red "現在地" (You Are Here) dot
    c.hline(23, 27, 38, gr[4])  # green evacuation route line along corridor
    c.vline(27, 37, 39, gr[4])  # green exit arrow tip!

    c.save("jp-j08-stair-mirror-sign")


# ==============================================================================
# QA 4x Contact Sheet Builder
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-getabako-lockers-lg", 4, 3, "A"),
    ("jp-j08-getabako-half-unit", 3, 3, "A"),
    ("jp-j08-hallway-sink-row", 4, 2, "B"),
    ("jp-j08-fire-hydrant-box", 2, 3, "A"),
    ("jp-j08-trophy-case-hall", 3, 3, "A"),
    ("jp-j08-umbrella-stand-sch", 2, 2, "B"),
    ("jp-j08-hallway-bench-wood", 3, 2, "B"),
    ("jp-j08-wall-speaker-clock", 2, 2, "A"),
    ("jp-j08-classroom-door-sign", 3, 3, "A"),
    ("jp-j08-stair-mirror-sign", 2, 3, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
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
        "J08 Japanese School Entrance & Corridor - Batch j08_b02 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        sy = y0 + 10 + (260 - up.height) // 2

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
    gen_getabako_lockers_lg()
    gen_getabako_half_unit()
    gen_hallway_sink_row()
    gen_fire_hydrant_box()
    gen_trophy_case_hall()
    gen_umbrella_stand_sch()
    gen_hallway_bench_wood()
    gen_wall_speaker_clock()
    gen_classroom_door_sign()
    gen_stair_mirror_sign()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
