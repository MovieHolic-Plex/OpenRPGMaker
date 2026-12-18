#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior / b08_desk.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-desk-study.png    (32x32, 2x2) - Study desk with upper bookshelf hutch
  2. jp-ogv2-in-dresser-low.png   (32x16, 2x1) - Low wooden 3-drawer dresser/chest
  3. jp-ogv2-in-fd-stool.png      (16x16, 1x1) - Diner counter round red stool
  4. jp-ogv2-in-fd-noren.png      (16x32, 1x2) - Doorway 3-panel indigo noren with white hem
  5. jp-ogv2-in-fd-menu-board.png (32x32, 2x2) - Wooden-framed wall menu board (no text)
  6. jp-ogv2-in-fd-zashiki.png    (64x32, 4x2) - Raised 4-tatami zashiki dining platform

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pure black pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground/wall contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-desk-study.png (32x32, 2x2) - Study Desk with Bookshelf Hutch
# =============================================================================
def gen_desk_study() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, white, steel = R["cream"], R["white"], R["steel"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    fol, grn, blue, navy, pink, teal = (
        R["foliage"], R["green"], R["blue"], R["navy"], R["pink"], R["teal"]
    )

    # --- Ground & wall contact shadows (opaque ink ramp) ---
    # Left drawer pedestal ground shadow
    for x in range(4, 14):
        c.shadow(x, 29, inner=(x <= 12))
        c.shadow(x, 30, inner=(5 <= x <= 12))
    # Knee-well recessed floor shadow
    for y in range(27, 30):
        for x in range(13, 26):
            c.shadow(x, y, inner=(y <= 28))
    # Right legs & bottom-right ground shadow
    for y in range(24, 31):
        c.shadow(29, y, inner=(y <= 29))
        if y >= 26:
            c.shadow(30, y, inner=False)
    for x in range(25, 30):
        c.shadow(x, 30, inner=(x <= 28))
    # Subtle wall shadow right of upper hutch
    for y in range(3, 15):
        c.shadow(28, y, inner=False)

    # --- Upper Bookshelf Hutch (x=4..27, y=1..14) ---
    # 3/4 Top Plank of Hutch (y=1..3)
    c.hline(5, 17, 1, wood[1])
    c.hline(18, 26, 1, wood[0])
    c.set(4, 2, wood[1])
    c.set(27, 2, dw[0])
    for x in range(5, 27):
        if x < 15:
            col = cedar[6] if x % 5 != 0 else cedar[5]
        elif x < 23:
            col = cedar[5] if x % 4 != 0 else wood[6]
        else:
            col = cedar[4]
        c.set(x, 2, col)
    # Front lip of hutch top board (y=3)
    c.set(4, 3, wood[2])
    c.hline(5, 18, 3, cedar[6])
    c.hline(19, 26, 3, cedar[5])
    c.set(27, 3, wood[0])

    # Hutch side uprights (x=4..5 and x=26..27, y=4..14)
    for y in range(4, 15):
        c.set(4, y, wood[1])
        c.set(5, y, cedar[5] if y < 10 else cedar[4])
        c.set(26, y, cedar[3] if y < 10 else wood[4])
        c.set(27, y, dw[0])

    # Deep recessed backboards for both shelf bays
    c.rect(6, 4, 25, 8, dw[1])
    c.hline(6, 25, 4, dw[0])
    c.rect(6, 10, 25, 14, dw[1])
    c.hline(6, 25, 10, dw[0])

    # Helper to draw a vertical 2px book with 3/4 page-block top
    def draw_book_2px(bx: int, y_top: int, y_bot: int, c_lit, c_shd, band=None) -> None:
        c.set(bx, y_top, cream[6])
        c.set(bx + 1, y_top, white[4])
        for by in range(y_top + 1, y_bot + 1):
            c.set(bx, by, c_lit)
            c.set(bx + 1, by, c_shd)
        if band is not None and y_top + 2 <= y_bot:
            c.set(bx, y_top + 2, band)

    # Upper Shelf Books (y=4..8, x=6..25)
    draw_book_2px(6, 4, 8, red[3], red[1], yel[4])       # Crimson kanji dictionary
    draw_book_2px(8, 5, 8, fol[4], fol[2], cream[5])     # Forest green science book
    draw_book_2px(10, 4, 8, navy[3], navy[1], white[5])  # Tall navy encyclopedia
    draw_book_2px(12, 5, 8, yel[4], org[3], red[3])      # Ochre workbook
    # Slim sky-blue ring binder at x=14
    c.set(14, 5, cream[5])
    c.vline(14, 6, 8, blue[4])
    c.set(14, 7, white[6])
    draw_book_2px(15, 4, 8, blue[3], blue[1], yel[4])    # Cerulean textbook
    draw_book_2px(17, 5, 8, pink[3], pink[1], cream[5])  # Plum literature book
    # Steel L-bookend at x=19
    c.vline(19, 6, 8, steel[4])
    c.set(19, 8, steel[2])
    # Neat horizontal mini-stack of 2 notebooks on right (x=20..24, y=6..8)
    c.hline(20, 23, 6, red[4])
    c.set(24, 6, cream[6])
    c.hline(20, 23, 7, cream[5])
    c.set(24, 7, cream[3])
    c.hline(20, 24, 8, teal[3])
    c.set(24, 8, teal[1])

    # Middle Hutch Shelf Board (y=9, x=5..26)
    c.hline(5, 17, 9, cedar[5])
    c.hline(18, 26, 9, cedar[4])
    c.set(18, 9, cedar[5])

    # Lower Shelf & Cubby Divider (x=18, y=10..14)
    c.vline(18, 10, 14, cedar[3])
    c.set(18, 10, wood[2])

    # Lower Left Bay Books (x=6..17, y=10..14)
    draw_book_2px(6, 10, 14, grn[4], fol[2], cream[6])    # Matcha textbook
    draw_book_2px(8, 11, 14, yel[5], yel[2], org[3])      # Bright yellow reference
    draw_book_2px(10, 10, 14, blue[4], navy[2], white[5]) # Tall cobalt binder
    draw_book_2px(12, 11, 14, pink[4], pink[2], None)     # Lavender notebook
    draw_book_2px(14, 10, 14, red[4], maple[2], yel[4])   # Vermilion dictionary
    # Leaning slim notebook at x=16..17
    c.set(16, 11, cream[5])
    c.set(16, 12, navy[4]); c.set(17, 12, navy[2])
    c.set(16, 13, navy[3]); c.set(17, 13, navy[1])
    c.set(17, 14, navy[1])

    # Lower Right Open Cubby Bay (x=19..25, y=10..14)
    c.hline(19, 25, 14, wood[3])
    c.hline(19, 25, 13, wood[2])
    # Small cream stationery box & brass desk clock inside cubby
    c.rect(20, 12, 22, 13, cream[5])
    c.vline(22, 12, 13, cream[3])
    c.set(21, 12, red[3])  # tiny label dot
    c.set(24, 12, yel[5])
    c.set(24, 13, yel[3])

    # --- 3/4 Spacious Polished Wooden Study Tabletop (x=2..29, y=15..22) ---
    # Clear top plane so mappers can place desk lamps/books on top cleanly
    c.hline(2, 4, 15, wood[1])
    c.hline(5, 26, 15, wood[3])   # hutch-to-desktop join crease
    c.hline(27, 29, 15, wood[0])

    for y in range(16, 21):
        for x in range(2, 30):
            if x == 2:
                c.set(x, y, wood[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif x == 3:
                c.set(x, y, cedar[6] if y < 20 else cedar[5])
            elif x == 28:
                c.set(x, y, cedar[4] if y < 19 else wood[5])
            elif y == 16 and 5 <= x <= 26:
                # Subtle ambient shadow cast just in front of bookcase hutch
                c.set(x, y, cedar[4] if x < 16 else wood[5])
            else:
                # Warm keyaki/oak wood grain with top-left sunlit sheen
                if x + y < 28:
                    col = cedar[6] if ((x + y * 3) % 5 == 0) else cedar[5]
                elif x > 22 and y > 18:
                    col = wood[6] if (x % 3 == 0) else cedar[4]
                else:
                    col = cedar[5] if ((x + y * 2) % 4 != 0) else cedar[4]
                c.set(x, y, col)

    # Crisp sunlit front bullnose lip (y=21) & front edge thickness (y=22)
    c.set(2, 21, wood[2])
    c.hline(3, 19, 21, cedar[6])
    c.hline(20, 28, 21, cedar[5])
    c.set(29, 21, dw[0])

    c.set(2, 22, wood[1])
    c.hline(3, 15, 22, wood[4])
    c.hline(16, 28, 22, wood[3])
    c.set(29, 22, dw[0])

    # --- Under-Desk Overhang Shadow, Left 2-Drawer Pedestal & Right Legs (y=23..29) ---
    c.hline(3, 28, 23, dw[0])
    c.set(3, 23, wood[1])

    # Left 2-Drawer Pedestal (x=3..12, y=24..29)
    for y in range(24, 30):
        c.set(3, y, wood[1])
        c.set(4, y, cedar[4] if y < 27 else wood[4])
        c.set(11, y, wood[2])
        c.set(12, y, dw[0])
    c.hline(3, 12, 29, dw[0])
    c.hline(4, 10, 29, wood[1])

    # Top drawer (x=5..10, y=24..25)
    c.hline(5, 10, 24, cedar[4])
    c.set(10, 24, wood[4])
    c.hline(5, 10, 25, wood[4])
    c.set(7, 25, steel[6]); c.set(8, 25, steel[4])  # brushed metal pull

    # Drawer divider rail (y=26)
    c.hline(4, 11, 26, wood[1])
    c.set(4, 26, wood[3])

    # Bottom drawer (x=5..10, y=27..28)
    c.hline(5, 10, 27, cedar[4])
    c.set(10, 27, wood[3])
    c.hline(5, 10, 28, wood[3])
    c.set(7, 28, steel[5]); c.set(8, 28, steel[3])  # brushed metal pull

    # Recessed Modesty Panel inside Knee-Well (x=13..25, y=24..27)
    c.hline(13, 25, 24, dw[1])
    for y in range(25, 27):
        for x in range(13, 26):
            c.set(x, y, wood[1] if (x < 19 and y == 25) else dw[1])
    c.hline(13, 25, 27, dw[0])

    # Right Wooden Legs (back leg peek x=24..25, front sturdy leg x=26..28, y=24..29)
    c.vline(25, 24, 27, dw[0])
    for y in range(24, 30):
        c.set(26, y, cedar[4] if y < 28 else wood[3])
        c.set(27, y, wood[3] if y < 28 else wood[2])
        c.set(28, y, dw[0])
    c.set(26, 29, wood[2])
    c.set(27, 29, wood[1])

    return c.save("jp-ogv2-in-desk-study.png")


# =============================================================================
# 2. jp-ogv2-in-dresser-low.png (32x16, 2x1) - Low Wooden 3-Drawer Dresser
# =============================================================================
def gen_dresser_low() -> Path:
    c = Canvas(32, 16)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    cream, steel = R["cream"], R["steel"]

    # --- Ground contact shadow (bottom & right) ---
    for x in range(3, 31):
        c.shadow(x, 14, inner=(x <= 29))
        if 4 <= x <= 29:
            c.shadow(x, 15, inner=(6 <= x <= 27))
    for y in range(4, 15):
        c.shadow(30, y, inner=False)
        if y >= 7:
            c.shadow(29, y, inner=True)

    # --- 3/4 Overhanging Wooden Top Plane (x=1..29, y=1..6) ---
    # Clean flat surface for lamps, clocks & dolls
    c.hline(2, 18, 1, wood[1])
    c.hline(19, 28, 1, wood[0])

    for y in range(2, 5):
        for x in range(1, 30):
            if x == 1:
                c.set(x, y, wood[1])
            elif x == 29:
                c.set(x, y, dw[0])
            elif x == 2:
                c.set(x, y, cedar[6])
            elif x == 28:
                c.set(x, y, cedar[4] if y == 2 else wood[5])
            else:
                if y == 2 and 4 <= x <= 11:
                    col = cream[5] if x % 3 == 0 else cedar[6]
                elif x + y < 18:
                    col = cedar[6] if ((x + y) % 3 != 0) else cedar[5]
                elif x > 21 and y == 4:
                    col = wood[6]
                else:
                    col = cedar[5] if ((x + y * 2) % 4 != 0) else cedar[4]
                c.set(x, y, col)

    # Crisp sunlit front top bevel lip (y=5) & front overhang fascia (y=6)
    c.set(1, 5, wood[2])
    c.hline(2, 20, 5, cedar[6])
    c.hline(21, 28, 5, cedar[5])
    c.set(29, 5, dw[0])

    c.set(1, 6, wood[1])
    c.hline(2, 15, 6, wood[4])
    c.hline(16, 28, 6, wood[3])
    c.set(29, 6, dw[0])

    # --- Front 3-Drawer Chest Body (x=2..28, y=7..13) ---
    # Under-top overhang shadow line (y=7)
    c.hline(2, 28, 7, dw[0])
    c.set(2, 7, wood[1])

    # Outer frame stiles & two inner vertical stiles
    # Layout: [2..3 stile] [4..10 D1] [11 div] [12..18 D2] [19 div] [20..26 D3] [27..28 stile]
    for y in range(8, 13):
        c.set(2, y, wood[1])
        c.set(3, y, cedar[4] if y < 11 else wood[4])
        c.set(11, y, wood[2] if y < 12 else wood[1])
        c.set(19, y, wood[2] if y < 12 else wood[1])
        c.set(27, y, wood[3] if y < 11 else wood[2])
        c.set(28, y, dw[0])

    # Three symmetrical 7px-wide drawers (centers at x=7, 15, 23)
    drawers = [(4, 10, 0), (12, 18, 0), (20, 26, -1)]
    for dx0, dx1, bias in drawers:
        cx = dx0 + 3
        # Top drawer bevel (y=8)
        top_c = cedar[5] if bias == 0 else cedar[4]
        c.hline(dx0, dx1 - 1, 8, top_c)
        c.set(dx1, 8, wood[3] if bias == 0 else wood[2])
        # Upper drawer face (y=9)
        c.hline(dx0, dx1, 9, cedar[4] if bias == 0 else wood[5])
        c.set(dx0, 9, cedar[5] if bias == 0 else cedar[4])
        c.set(dx1, 9, wood[3])
        # Mid drawer face + centered 3px brushed-steel cup pull (y=10)
        c.hline(dx0, dx1, 10, wood[4] if bias == 0 else wood[3])
        c.set(cx - 1, 10, steel[6])
        c.set(cx, 10, steel[5])
        c.set(cx + 1, 10, steel[3])
        # Lower drawer face + pull shadow (y=11)
        c.hline(dx0, dx1, 11, wood[3] if bias == 0 else wood[2])
        c.set(cx, 11, wood[1])
        c.set(cx + 1, 11, dw[1])
        # Recessed bottom seam (y=12)
        c.hline(dx0, dx1, 12, dw[1] if bias == 0 else dw[0])

    # Base apron rail (y=13) & left/right sturdy wooden bracket feet (y=14)
    c.set(2, 13, wood[1])
    c.hline(3, 15, 13, wood[3])
    c.hline(16, 27, 13, wood[2])
    c.set(28, 13, dw[0])

    # Left bracket foot (x=2..6, y=14) & Right bracket foot (x=24..28, y=14)
    c.set(2, 14, wood[1]); c.set(3, 14, wood[3]); c.set(4, 14, wood[2]); c.set(5, 14, wood[1]); c.set(6, 14, dw[0])
    c.set(24, 14, dw[1]); c.set(25, 14, wood[2]); c.set(26, 14, wood[1]); c.set(27, 14, dw[0]); c.set(28, 14, dw[0])

    return c.save("jp-ogv2-in-dresser-low.png")


# =============================================================================
# 3. jp-ogv2-in-fd-stool.png (16x16, 1x1) - Diner Counter Round Red Stool
# =============================================================================
def gen_fd_stool() -> Path:
    c = Canvas(16, 16)
    red, maple, pink = R["red"], R["maple"], R["pink"]
    steel, kuro = R["steel"], R["kuro"]

    # --- Ground contact shadow (elliptical bottom-right under disc base) ---
    for x in range(5, 13):
        c.shadow(x, 14, inner=(x <= 11))
    for x in range(6, 12):
        c.shadow(x, 15, inner=False)
    c.shadow(12, 13, inner=False)

    # --- Circular Brushed-Steel Floor Base & Slender Chrome Post (y=9..14) ---
    # 3/4 elliptical chrome floor disc (x=4..11, y=12..14)
    c.hline(5, 10, 12, steel[3])
    c.set(5, 12, steel[4]); c.set(10, 12, steel[2])

    c.set(4, 13, steel[2])
    c.set(5, 13, steel[6])
    c.set(6, 13, steel[5])
    c.set(7, 13, steel[4])
    c.set(8, 13, steel[3])
    c.set(9, 13, steel[3])
    c.set(10, 13, steel[2])
    c.set(11, 13, kuro[1])

    c.set(5, 14, kuro[2])
    c.hline(6, 9, 14, kuro[1])
    c.set(10, 14, kuro[0])

    # Slender 2px central chrome tubular leg (x=7..8, y=9..12)
    c.set(6, 9, kuro[1]); c.set(7, 9, kuro[0]); c.set(8, 9, kuro[0]); c.set(9, 9, kuro[0])
    c.set(7, 10, steel[5]); c.set(8, 10, kuro[2])
    c.set(7, 11, steel[6]); c.set(8, 11, steel[2])
    c.set(7, 12, steel[6]); c.set(8, 12, steel[2])

    # --- Plump Round Crimson Vinyl Cushion (x=3..12, y=3..8) ---
    # y=3: top back arc
    c.hline(5, 8, 3, red[1])
    c.hline(9, 10, 3, maple[1])

    # y=4: upper sunlit vinyl crown
    c.set(4, 4, red[2])
    c.set(5, 4, red[5]); c.set(6, 4, pink[5]); c.set(7, 4, red[5])
    c.set(8, 4, red[4]); c.set(9, 4, red[3]); c.set(10, 4, red[2])
    c.set(11, 4, maple[0])

    # y=5: main plump 3/4 oval top plane
    c.set(3, 5, red[1])
    c.set(4, 5, red[5]); c.set(5, 5, pink[5]); c.set(6, 5, red[5])
    c.set(7, 5, red[4]); c.set(8, 5, red[4]); c.set(9, 5, red[3])
    c.set(10, 5, red[3]); c.set(11, 5, maple[3]); c.set(12, 5, maple[0])

    # y=6: front-top vinyl curve & piping highlight
    c.set(3, 6, red[1])
    c.set(4, 6, red[4]); c.set(5, 6, red[5]); c.set(6, 6, red[5])
    c.set(7, 6, red[4]); c.set(8, 6, red[3]); c.set(9, 6, red[3])
    c.set(10, 6, red[2]); c.set(11, 6, maple[2]); c.set(12, 6, maple[0])

    # y=7: vertical cylindrical side bolster of cushion
    c.set(3, 7, maple[1])
    c.set(4, 7, red[3]); c.set(5, 7, red[3]); c.set(6, 7, red[3])
    c.set(7, 7, red[2]); c.set(8, 7, red[2]); c.set(9, 7, maple[2])
    c.set(10, 7, maple[2]); c.set(11, 7, maple[1]); c.set(12, 7, red[0])

    # y=8: shaded lower vinyl tuck & rim
    c.set(4, 8, maple[0])
    c.set(5, 8, maple[2]); c.set(6, 8, red[1]); c.set(7, 8, red[1])
    c.set(8, 8, maple[1]); c.set(9, 8, maple[1]); c.set(10, 8, red[0])
    c.set(11, 8, red[0])

    return c.save("jp-ogv2-in-fd-stool.png")


# =============================================================================
# 4. jp-ogv2-in-fd-noren.png (16x32, 1x2) - Doorway 3-Panel Indigo Noren
# =============================================================================
def gen_fd_noren() -> Path:
    c = Canvas(16, 32)
    cedar, wood = R["cedar"], R["wood"]
    navy, blue = R["navy"], R["blue"]
    white, cw = R["white"], R["coolwhite"]

    # Preserves upper-doorway placement (y=3..16) so actors walk underneath (y=17..31 CLEAR)
    # Subtle wall drop-shadow to the right of rod & rightmost panel
    c.shadow(15, 4, inner=False)
    for y in range(6, 17):
        c.shadow(15, y, inner=False)

    # --- Bamboo / Cedar Hanging Pole (noren-bou, x=0..14, y=3..4) ---
    c.set(0, 3, wood[2]); c.set(0, 4, wood[1])
    c.set(14, 3, wood[2]); c.set(14, 4, wood[0])
    for x in range(1, 14):
        is_node = x in (5, 10)
        c.set(x, 3, wood[5] if is_node else (cedar[6] if x < 9 else cedar[5]))
        c.set(x, 4, wood[3] if is_node else (cedar[4] if x < 9 else wood[4]))

    # Cloth hanging loops (chichi) wrapping over the bamboo pole at each panel's corners
    for lx, is_right in [(1, False), (4, True), (6, False), (9, True), (11, False), (13, True)]:
        c.set(lx, 3, navy[3] if not is_right else navy[2])
        c.set(lx, 4, navy[2] if not is_right else navy[1])

    # Tiny dark slit pinches right under the pole at x=5, 10 (y=5); y=6..16 are open slits
    c.set(5, 5, navy[0])
    c.set(10, 5, navy[0])

    # --- 3 Split Woven Indigo Cloth Panels (x=1..4, 6..9, 11..14, y=5..16) ---
    # Zero lettering; woven indigo drape folds + crisp white bottom border band
    panels = [(1, 1), (6, 0), (11, -1)]
    for fx, lit_bias in panels:
        for y in range(5, 17):
            for dx in range(4):
                x = fx + dx
                if y == 5:
                    # Under-pole gathered cloth shadow
                    col = navy[2] if (dx == 1 and lit_bias >= 0) else (navy[0] if dx == 3 else navy[1])
                elif y <= 13:
                    # Sculpted vertical linen/cotton drape + subtle woven slub texture
                    if dx == 0:
                        col = navy[4] if (lit_bias > 0 and y < 10) else (navy[3] if y < 11 else navy[2])
                    elif dx == 1:
                        if y in (7, 9) and lit_bias >= 0:
                            col = navy[5]
                        else:
                            col = navy[4] if y < 12 else navy[3]
                    elif dx == 2:
                        if (x + y) % 5 == 0:
                            col = blue[2]
                        else:
                            col = navy[3] if y < 9 else navy[2]
                    else:
                        col = navy[1] if y < 10 else navy[0]
                elif y == 14:
                    # Upper row of crisp white dyed border band (no text)
                    if dx == 0:
                        col = white[5] if lit_bias >= 0 else cw[4]
                    elif dx == 1:
                        col = white[6]
                    elif dx == 2:
                        col = white[5] if lit_bias >= 0 else cw[4]
                    else:
                        col = cw[2]
                elif y == 15:
                    # Lower row of white dyed border band with fold shading
                    if dx == 0:
                        col = cw[4]
                    elif dx == 1:
                        col = white[6] if lit_bias >= 0 else white[5]
                    elif dx == 2:
                        col = cw[4] if lit_bias >= 0 else cw[3]
                    else:
                        col = cw[1]
                else:
                    # y == 16: crisp indigo stitched bottom hem edge
                    col = navy[2] if dx == 0 else (navy[3] if dx == 1 else (navy[2] if dx == 2 else navy[0]))
                c.set(x, y, col)

    return c.save("jp-ogv2-in-fd-noren.png")


# =============================================================================
# 5. jp-ogv2-in-fd-menu-board.png (32x32, 2x2) - Wooden Wall Menu Board
# =============================================================================
def gen_fd_menu_board() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    kuro, cream, white, cw = R["kuro"], R["cream"], R["white"], R["coolwhite"]
    red, maple, org, yel = R["red"], R["maple"], R["orange"], R["yellow"]
    fol, grn, blue, navy = R["foliage"], R["green"], R["blue"], R["navy"]

    # --- Wall drop shadow (right & bottom of overhanging frame) ---
    for y in range(5, 29):
        c.shadow(29, y, inner=(y <= 27))
        if y >= 6:
            c.shadow(30, y, inner=False)
    for x in range(4, 30):
        c.shadow(x, 28, inner=(x <= 28))
        if 5 <= x <= 29:
            c.shadow(x, 29, inner=False)

    # Brass wall-mounting rings at top (x=8, x=23, y=2..3)
    c.set(8, 2, kuro[2]); c.set(8, 3, yel[4])
    c.set(23, 2, kuro[2]); c.set(23, 3, yel[3])

    # --- 3/4 Wooden Frame: Protruding Top Cornice (y=3..5) & Bottom Chalk Ledge (y=26..27) ---
    c.hline(3, 17, 3, wood[1])
    c.hline(18, 28, 3, wood[0])
    c.set(8, 3, yel[4]); c.set(23, 3, yel[3])

    # Sunlit 3/4 top ledge of wooden frame (y=4)
    c.set(2, 4, wood[2])
    c.hline(3, 16, 4, cedar[6])
    c.hline(17, 27, 4, cedar[5])
    c.set(28, 4, cedar[4])
    c.set(29, 4, dw[0])

    # Overhanging front molding lip (y=5)
    c.set(2, 5, wood[1])
    c.hline(3, 15, 5, cedar[5])
    c.hline(16, 27, 5, wood[5])
    c.set(28, 5, wood[3])
    c.set(29, 5, dw[0])

    # Left & Right wooden stiles (y=6..25, x=3..4 and x=27..28)
    for y in range(6, 26):
        c.set(3, y, wood[1])
        c.set(4, y, cedar[5] if y < 16 else cedar[4])
        c.set(27, y, wood[4] if y < 16 else wood[3])
        c.set(28, y, dw[0])

    # Protruding bottom wooden chalk tray ledge (y=26..27, x=2..29)
    c.set(2, 26, wood[2])
    c.hline(3, 18, 26, cedar[5])
    c.hline(19, 28, 26, cedar[4])
    c.set(29, 26, dw[0])
    # Tiny white & yellow chalk sticks resting on the ledge
    c.set(9, 26, white[6]); c.set(10, 26, cw[4])
    c.set(13, 26, yel[5])

    c.set(2, 27, wood[1])
    c.hline(3, 16, 27, wood[3])
    c.hline(17, 28, 27, wood[2])
    c.set(29, 27, dw[0])

    # --- Recessed Matte Slate Interior (x=5..26, y=6..25) ---
    for y in range(6, 26):
        for x in range(5, 27):
            if y == 6 or x == 5:
                c.set(x, y, kuro[0])  # crisp recessed frame cast shadow
            elif 12 <= x + y <= 24 and (x + y) % 2 == 0:
                c.set(x, y, kuro[2])  # subtle matte slate sheen
            else:
                c.set(x, y, kuro[1])

    # --- 4 Menu Rows: Beveled Color Strip + Price Dots + Miniature Dish Card (NO text) ---
    # Row y-origins: 7, 12, 17, 22
    plaque_specs = [
        (7,  red[5], red[3], maple[2], yel[5]),   # Row 1: Vermilion Ramen/Specialty
        (12, grn[5], grn[3], fol[2],   yel[5]),   # Row 2: Matcha / Tempura Teishoku
        (17, yel[5], org[4], org[2],   white[6]), # Row 3: Golden Curry Rice
        (22, blue[5], blue[3], navy[2], white[6]),# Row 4: Seafood / Sushi Don
    ]
    for ry, c_hi, c_mid, c_shd, c_pin in plaque_specs:
        # 1) Colored wooden item plaque (x=6..13, y=ry..ry+2) + 1px bottom/right shadow
        c.hline(6, 12, ry, c_hi)
        c.set(13, ry, c_mid)
        c.hline(6, 12, ry + 1, c_mid)
        c.set(13, ry + 1, c_shd)
        c.set(7, ry + 1, c_pin)  # brass/silver mounting pin dot (not a letter!)
        c.hline(6, 13, ry + 2, c_shd)
        c.hline(7, 14, ry + 3, kuro[0])
        c.vline(14, ry + 1, ry + 3, kuro[0])

        # 2) Price leader & value dots (x=15, 17 at y=ry+1)
        c.set(15, ry + 1, cw[4])
        c.set(17, ry + 1, yel[5])
        c.set(17, ry + 2, kuro[0])

        # 3) Cream picture card frame (x=19..25, y=ry..ry+3) + right shadow x=26
        for cy in range(ry, ry + 4):
            for cx in range(19, 26):
                if cy == ry or cx == 19:
                    c.set(cx, cy, white[5])
                elif cy == ry + 3 or cx == 25:
                    c.set(cx, cy, cream[3])
                else:
                    c.set(cx, cy, cream[5])
        c.vline(26, ry + 1, ry + 3, kuro[0])

    # Miniature Dish Pixel Art inside the 4 Cards (interior x=20..24, y=ry+1..ry+2):
    # Card 1 (y=7..10): Hot Ramen Bowl (golden broth, scallion, crimson ceramic bowl)
    c.set(21, 8, grn[4]); c.set(22, 8, yel[4]); c.set(23, 8, white[6])
    c.hline(20, 24, 9, red[3])
    c.set(24, 9, maple[2])

    # Card 2 (y=12..15): Tempura Bento Box (salad, golden shrimp tempura, white rice)
    c.set(20, 13, grn[4]); c.set(21, 13, yel[5]); c.set(22, 13, org[4]); c.set(23, 13, white[6]); c.set(24, 13, white[5])
    c.hline(20, 24, 14, dw[2])
    c.set(22, 14, red[3])

    # Card 3 (y=17..20): Japanese Curry Rice (rich brown curry left, white rice + pickle right)
    c.set(20, 18, org[3]); c.set(21, 18, org[2]); c.set(22, 18, yel[5]); c.set(23, 18, white[6]); c.set(24, 18, red[4])
    c.set(20, 19, wood[4]); c.set(21, 19, org[2]); c.set(22, 19, org[3]); c.set(23, 19, white[6]); c.set(24, 19, cw[4])

    # Card 4 (y=22..25): Tuna & Salmon Sushi Pair on Blue Dish
    c.set(20, 23, red[4]); c.set(21, 23, red[3]); c.set(23, 23, org[5]); c.set(24, 23, org[4])
    c.hline(20, 24, 24, blue[3])
    c.set(21, 24, white[6]); c.set(23, 24, white[6])

    return c.save("jp-ogv2-in-fd-menu-board.png")


# =============================================================================
# 6. jp-ogv2-in-fd-zashiki.png (64x32, 4x2) - Raised 4-Tatami Zashiki Platform
# =============================================================================
def gen_fd_zashiki() -> Path:
    c = Canvas(64, 32)
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    straw, moss = R["straw"], R["moss"]
    navy, kuro = R["navy"], R["kuro"]

    # --- Ground contact shadow (bottom & east edge) ---
    for x in range(2, 64):
        c.shadow(x, 29, inner=(x <= 62))
        if 3 <= x <= 63:
            c.shadow(x, 30, inner=(5 <= x <= 61))
    for y in range(3, 30):
        c.shadow(63, y, inner=(y >= 6 and y <= 28))

    # --- Outer Darkwood Outline & 1px West / East Wooden Borders ---
    # Platform spans x=1..62, y=1..28
    c.hline(1, 36, 1, dw[1])
    c.hline(37, 62, 1, dw[0])
    c.vline(1, 1, 28, dw[1])
    c.vline(62, 1, 28, dw[0])

    # Spec: "서쪽·동쪽 가장자리에 나무 테두리 1px" (x=2 on West, x=61 on East, y=2..23)
    for y in range(2, 24):
        c.set(2, y, cedar[5] if y < 13 else cedar[4])
        c.set(61, y, cedar[4] if y < 13 else wood[5])

    # --- 4 Horizontal-Oblong Staggered Tatami Mats (x=3..60, y=2..23) ---
    # Spec: "위는 다다미 네 장(가로로 긴 모양, 반 장 어긋난 깔기, 결은 가로줄, 장 둘레는 짙은 가장자리 띠).
    #        방석·좌탁은 그려져 있지 않다(zataku 를 따로 놓는다)."
    # Course 1 (y=2..12):  Mat A1 (3..31), Mat A2 (32..60)
    # Course 2 (y=13..23): Mat B1 half (3..16), Mat B2 full (17..45), Mat B3 half (46..60)
    mats = [
        (3, 31, 2, 12, 0),
        (32, 60, 2, 12, 1),
        (3, 16, 13, 23, 1),
        (17, 45, 13, 23, 0),
        (46, 60, 13, 23, 1),
    ]
    for mx0, mx1, my0, my1, tone_shift in mats:
        for y in range(my0, my1 + 1):
            dy = y - my0
            for x in range(mx0, mx1 + 1):
                # Dark woven cloth border band (tatami-beri) around each mat's perimeter
                on_top = (y == my0)
                on_bot = (y == my1)
                on_left = (x == mx0)
                on_right = (x == mx1)
                if on_top or on_bot:
                    # Crisp dark indigo-charcoal brocade tatami-beri on horizontal edges
                    if on_bot and my1 == 12:
                        col = kuro[1] if (x % 3 != 0) else navy[2]
                    elif (x + y) % 3 == 0:
                        col = moss[2] if (x + y < 48) else navy[2]
                    else:
                        col = navy[1] if (x < 40) else kuro[2]
                    c.set(x, y, col)
                    continue
                if on_left or on_right:
                    # Crisp dark perimeter trim on vertical mat ends
                    col = kuro[2] if on_left else moss[1]
                    if (x in (31, 16, 45)) and on_right:
                        col = kuro[1]
                    c.set(x, y, col)
                    continue

                # Horizontal igusa rush weave ("결은 가로줄") with calm top-left lighting
                lit_zone = (x * 0.45 + y) < 22
                shd_zone = (x * 0.45 + y) > 40
                stitch = ((x + dy * 3) % 6 == 0)

                if dy % 2 == 1:
                    # Brighter horizontal rush reed row
                    if lit_zone and tone_shift == 0:
                        col = straw[4] if stitch else straw[5]
                    elif shd_zone:
                        col = moss[4] if stitch else straw[4]
                    else:
                        col = straw[4] if not stitch else moss[4]
                else:
                    # Alternating sage-straw horizontal reed groove
                    if lit_zone:
                        col = moss[4] if tone_shift == 0 else straw[4]
                    elif shd_zone:
                        col = straw[3] if not stitch else moss[3]
                    else:
                        col = moss[4] if (not stitch and tone_shift == 0) else straw[3]
                c.set(x, y, col)

    # --- South Front Raised Wooden Platform Thickness ("남쪽 앞면은 나무 단 두께 띠 한 줄", y=24..28) ---
    # y=24: Crisp sunlit front-top wooden kamachi lip
    c.hline(2, 40, 24, cedar[6])
    c.hline(41, 61, 24, cedar[5])
    # Subtle 3-beam joinery ticks matching original architectural rhythm (x=21, x=42)
    c.set(21, 24, cedar[4]); c.set(42, 24, cedar[4])

    # y=25..27: Planed wooden platform fascia band with vertical joinery seams
    for x in range(2, 62):
        is_joint = x in (21, 42)
        if is_joint:
            c.set(x, 25, wood[3])
            c.set(x, 26, wood[2])
            c.set(x, 27, wood[1])
        else:
            c.set(x, 25, cedar[5] if x < 22 else (cedar[4] if x < 43 else wood[5]))
            c.set(x, 26, wood[4] if x < 38 else wood[3])
            c.set(x, 27, wood[2] if x < 38 else wood[1])

    # y=28: Darkwood bottom kick-edge
    c.hline(1, 62, 28, dw[0])
    c.hline(2, 28, 28, dw[1])

    return c.save("jp-ogv2-in-fd-zashiki.png")


def main() -> None:
    generated = [
        gen_desk_study(),
        gen_dresser_low(),
        gen_fd_stool(),
        gen_fd_noren(),
        gen_fd_menu_board(),
        gen_fd_zashiki(),
    ]
    for p in generated:
        print(f"Generated {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
