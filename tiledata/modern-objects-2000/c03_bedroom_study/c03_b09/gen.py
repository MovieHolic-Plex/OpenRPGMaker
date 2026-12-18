#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c03_b09.

Batch c03_b09: 원룸 콤팩트 생활·간이식탁·소파베드 10종
All colours are 100% locked to harness/object-gen-v2/palettes/fable-city.json.
Binary alpha (0 or 255), 0 pure-black (#000000) pixels, material-coloured dark outlines,
Form-Class A/B/C physical-depth 3/4 orthographic projection, top-left warm light.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def outline_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
        rounded: bool = False,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if rounded and (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                is_edge = (x == x0 or x == x1 or y == y0 or y == y1)
                if rounded and (
                    (x == x0 + 1 and y == y0 + 1)
                    or (x == x1 - 1 and y == y0 + 1)
                    or (x == x0 + 1 and y == y1 - 1)
                    or (x == x1 - 1 and y == y1 - 1)
                ):
                    # ensure corner stays closed when outer pixel skipped
                    self.set(x, y, border)
                elif is_edge:
                    self.set(x, y, border)
                else:
                    self.set(x, y, fill)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c03-sofabed-compact (3x2 = 48x32, Form Class A)
# Compact oatmeal-grey armless tufted folding studio sofa-bed with wooden legs and mustard cushion
# ---------------------------------------------------------------------------
def gen_sofabed_compact() -> Path:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    co = R["concrete"]
    wh = R["white"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    md = R["midori"]
    pv = R["pavement"]

    # Ground contact shadow (bottom-right biased, opaque)
    c.rect(5, 29, 44, 30, pv[0])
    c.hline(6, 43, 28, pv[1])
    c.set(5, 30, (0, 0, 0, 0))
    c.set(44, 29, pv[1])

    # Rear legs (tucked higher & darker for 3/4 depth)
    for lx in (9, 37):
        c.rect(lx, 25, lx + 1, 27, wd[1])
        c.set(lx, 25, wd[2])

    # Front tapered oak legs
    for lx in (6, 39):
        c.vline(lx - 1, 25, 29, wd[0])
        c.vline(lx, 25, 29, cd[5])
        c.vline(lx + 1, 25, 29, cd[3])
        c.vline(lx + 2, 25, 28, wd[1])
        c.set(lx, 30, wd[0])
        c.set(lx + 1, 30, wd[0])

    # Wooden under-frame rail
    c.hline(5, 42, 24, cd[4])
    c.hline(5, 42, 25, wd[2])
    c.set(4, 24, wd[0])
    c.set(43, 24, wd[0])
    c.set(4, 25, wd[0])
    c.set(43, 25, wd[0])
    # Center support foot
    c.rect(23, 26, 24, 28, wd[1])

    # --- Backrest (Class A 5px top plane y=3..7 + front face y=8..14) ---
    # Softly rounded upholstered outer outline for backrest
    c.hline(6, 41, 2, st[0])
    c.set(5, 3, st[0])
    c.set(42, 3, st[0])
    c.vline(4, 4, 14, st[0])
    c.vline(43, 4, 14, st[0])
    # Top thickness plane of backrest (y=3..7, 5px deep)
    c.hline(6, 41, 3, co[5])
    c.hline(5, 42, 4, co[6])
    c.hline(5, 42, 5, co[5])
    c.hline(5, 42, 6, st[5])
    # Front crest highlight of backrest
    c.hline(5, 42, 7, wh[5])
    # Right side slight shade on backrest top
    for y in range(4, 7):
        c.set(41, y, st[4])
        c.set(42, y, st[3])

    # Backrest front cushion face (y=8..14)
    for y in range(8, 15):
        tone = co[5] if y < 11 else (st[5] if y < 13 else st[4])
        c.hline(5, 42, y, tone)
        c.set(5, y, co[6] if y < 12 else co[5])
        c.set(41, y, st[4])
        c.set(42, y, st[3])

    # Center split seam (folding studio sofa-bed mechanism)
    c.vline(23, 3, 14, st[2])
    c.vline(24, 3, 14, co[6])
    c.set(23, 2, st[0])

    # Tufting dimples on backrest front (4 buttons: x=10, 18, 29, 37 at y=11)
    for tx in (10, 18, 29, 37):
        c.set(tx, 10, st[3])
        c.set(tx, 11, st[1])
        c.set(tx + 1, 11, st[2])
        c.set(tx, 12, co[6])
        c.set(tx - 1, 10, st[4])
        c.set(tx + 1, 10, st[4])

    # Hinge crease shadow between backrest and seat
    c.hline(4, 43, 14, st[2])

    # --- Seat Deck (Class A 6px deep top plane y=15..20 + 1px piping y=20 + front face y=21..23) ---
    c.vline(3, 15, 23, st[0])
    c.vline(44, 15, 23, st[0])
    c.set(4, 14, st[0])
    c.set(43, 14, st[0])

    for y in range(15, 20):
        tone = co[6] if y in (16, 17) else co[5]
        c.hline(4, 43, y, tone)
        c.set(4, y, wh[5])
        c.set(42, y, st[4])
        c.set(43, y, st[3])

    # Center split seam continues onto seat
    c.vline(23, 15, 23, st[3])
    c.vline(24, 15, 20, wh[5])

    # Tufting dimples on seat top (x=9, 17, 29, 37 at y=17)
    for tx in (9, 17, 29, 37):
        c.set(tx, 17, st[2])
        c.set(tx + 1, 17, st[3])
        c.set(tx, 18, wh[5])

    # Crisp 1px front piping crest of seat
    c.hline(4, 43, 20, wh[5])
    c.set(43, 20, co[4])

    # Seat front vertical skirt/face (y=21..23)
    c.hline(4, 43, 21, st[4])
    c.hline(4, 43, 22, st[3])
    c.hline(4, 43, 23, st[1])
    for y in (21, 22):
        c.set(4, y, st[5])
        c.set(43, y, st[2])

    # --- Plump Mustard Throw Cushion (left side x=7..17, y=8..17) ---
    # Soft drop shadow cast by pillow onto backrest & seat
    c.vline(18, 10, 16, st[2])
    c.hline(9, 17, 18, st[2])
    c.set(17, 17, st[2])

    # Plump rounded cushion silhouette (cut rigid box corners so it feels soft & puffy!)
    for y in range(8, 18):
        for x in range(7, 18):
            if (x in (7, 17)) and (y in (8, 17)):
                continue
            is_border = (
                (y == 8 and 8 <= x <= 16)
                or (y == 17 and 8 <= x <= 16)
                or (x == 7 and 9 <= y <= 16)
                or (x == 17 and 9 <= y <= 16)
                or (x in (8, 16) and y in (9, 16))
            )
            if is_border:
                c.set(x, y, yl[1])
            else:
                d = (x - 8) + (y - 9)
                if d <= 3:
                    col = yl[5]
                elif d <= 7:
                    col = yl[4]
                elif d <= 10:
                    col = yl[3]
                else:
                    col = yl[2]
                c.set(x, y, col)
    # Soft button tuft / crease in center of mustard pillow
    c.hline(9, 14, 9, yl[5])
    c.set(12, 12, yl[2])
    c.set(13, 13, yl[2])
    c.set(11, 13, yl[4])

    # --- Folded Sage/Midori Knit Throw Blanket draped over right seat (x=32..41, y=15..23) ---
    c.vline(31, 16, 23, st[2])
    # Top portion on seat (y=15..19)
    for y in range(15, 20):
        for x in range(32, 42):
            if x == 32 or x == 41 or y == 15:
                c.set(x, y, md[1])
            else:
                col = md[6] if (x + y) % 3 == 0 and x < 39 else (md[5] if y < 18 else md[4])
                c.set(x, y, col)
    # Crest fold over front edge (y=20)
    c.hline(32, 41, 20, md[6])
    c.set(32, 20, md[1])
    c.set(41, 20, md[1])
    # Hanging drape over front face (y=21..23) + little fringe tassels at y=24
    for y in range(21, 24):
        for x in range(32, 42):
            if x in (32, 41):
                c.set(x, y, md[1])
            else:
                c.set(x, y, md[3] if y == 21 else md[2])
    for fx in range(33, 41, 2):
        c.set(fx, 24, md[5])
        c.set(fx + 1, 24, md[2])

    return c.save("mo2k-c03-sofabed-compact")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-folding-table-low (2x1 = 32x16, Form Class A)
# Low white folding floor table holding a cup ramen bowl, chopsticks, and smartphone
# ---------------------------------------------------------------------------
def gen_folding_table_low() -> Path:
    c = Canvas(2, 1)  # 32x16
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    kr = R["kuro"]
    pv = R["pavement"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    gn = R["green"]
    cd = R["cedar"]
    gl = R["glass"]
    tl = R["teal"]

    # Ground shadow under low table
    c.rect(4, 13, 28, 14, pv[1])
    c.hline(5, 27, 15, pv[2])

    # Rear folding steel legs (darker, 1px higher)
    for lx in (6, 24):
        c.vline(lx, 12, 13, st[1])
        c.vline(lx + 1, 12, 13, st[2])

    # Front folding steel legs with rubber feet
    for lx in (3, 27):
        c.vline(lx, 12, 14, st[1])
        c.vline(lx + 1, 12, 14, st[4])
        c.set(lx, 15, kr[1])
        c.set(lx + 1, 15, kr[0])

    # --- Low Table Top (Class A: 7px top plane y=3..9 + 1px front rim y=10 + 1px apron y=11) ---
    # Rounded rectangle table top x=2..29, y=2..11
    c.hline(4, 27, 2, cw[0])
    c.set(3, 3, cw[0])
    c.set(28, 3, cw[0])
    for y in range(4, 11):
        c.set(2, y, cw[0])
        c.set(29, y, cw[0])

    # Top plane fill (y=3..9)
    for y in range(3, 10):
        x0 = 4 if y == 3 else 3
        x1 = 27 if y == 3 else 28
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0:
                c.set(x, y, wh[6])
            elif x == x1:
                c.set(x, y, cw[4])
            else:
                c.set(x, y, wh[6] if (x + y < 22) else wh[5])

    # Front bevel crest (y=10) & slim moulded edge skirt (y=11..12)
    c.hline(3, 28, 10, wh[6])
    c.set(28, 10, wh[4])
    c.hline(3, 28, 11, cw[3])
    c.set(3, 11, cw[4])
    c.set(28, 11, cw[1])
    c.hline(3, 28, 12, cw[0])

    # --- Prop 1: Iconic Red Cup Ramen Bowl (x=6..14, y=1..8) ---
    # Table shadow under cup
    c.hline(7, 15, 8, cw[3])
    c.set(15, 7, cw[3])

    # Elliptical 3/4 cup rim & soup interior (y=1..5)
    c.hline(8, 12, 1, rd[1])
    c.set(7, 2, rd[1])
    c.set(13, 2, rd[1])
    c.hline(8, 12, 2, wh[6])  # inner white paper rim back
    c.set(6, 3, rd[1])
    c.set(14, 3, rd[1])
    c.set(7, 3, wh[6])
    c.set(13, 3, wh[5])
    # Spicy broth + golden noodles + green scallion bits inside!
    c.set(8, 3, og[3])
    c.set(9, 3, yl[4])
    c.set(10, 3, gn[3])  # scallion
    c.set(11, 3, yl[5])
    c.set(12, 3, rd[3])
    c.set(6, 4, rd[1])
    c.set(14, 4, rd[1])
    c.set(7, 4, yl[4])
    c.set(8, 4, yl[5])
    c.set(9, 4, og[4])
    c.set(10, 4, yl[4])
    c.set(11, 4, gn[4])  # scallion
    c.set(12, 4, og[3])
    c.set(13, 4, wh[5])
    # Peeled-back silver foil lid tab on left (x=5..6, y=2..3)
    c.set(5, 2, st[5])
    c.set(6, 2, st[6])
    c.set(5, 3, st[3])

    # Front lip of cup (y=5)
    c.hline(7, 13, 5, wh[6])
    c.set(6, 5, rd[1])
    c.set(14, 5, rd[1])
    # Tapered red-and-white cup body (y=6..8)
    c.set(7, 6, rd[0])
    c.set(8, 6, rd[4])
    c.set(9, 6, rd[3])
    c.set(10, 6, wh[6])  # logo patch
    c.set(11, 6, rd[3])
    c.set(12, 6, rd[2])
    c.set(13, 6, rd[0])

    c.set(7, 7, rd[0])
    c.set(8, 7, wh[5])
    c.set(9, 7, rd[3])
    c.set(10, 7, rd[3])
    c.set(11, 7, wh[4])
    c.set(12, 7, rd[2])
    c.set(13, 7, rd[0])

    c.hline(8, 12, 8, rd[0])

    # --- Prop 2: Pair of Slim Wooden Chopsticks on Tiny Ceramic Rest (x=14..19, y=7..9) ---
    c.set(18, 7, tl[3])  # tiny teal ceramic chopstick rest
    c.set(18, 9, tl[2])
    c.hline(14, 19, 7, cd[5])  # upper chopstick (1px slim!)
    c.set(14, 7, cd[6])
    c.hline(14, 19, 9, cd[4])  # lower chopstick separated by 1px white tabletop gap!
    c.set(14, 9, cd[5])

    # --- Prop 3: Smartphone lying flat on right (x=20..26, y=4..8) ---
    c.rect(20, 4, 26, 8, kr[1])
    c.hline(21, 26, 9, cw[3])  # tiny cast shadow
    # Glowing video screen (landscape mode while eating ramen!)
    c.rect(21, 5, 25, 7, gl[5])
    c.set(21, 5, gl[6])
    c.set(22, 5, gl[6])
    c.set(23, 6, rd[3])  # tiny YouTube-style play icon accent
    c.set(24, 7, gl[3])
    c.set(25, 7, gl[3])

    return c.save("mo2k-c03-folding-table-low")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-bed-tray-laptop (1x1 = 16x16, Form Class A)
# Compact bamboo folding bed-tray with laptop, warm mug, and croissant
# ---------------------------------------------------------------------------
def gen_bed_tray_laptop() -> Path:
    c = Canvas(1, 1)  # 16x16
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    cw = R["coolwhite"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    br = R["brick"]
    dw = R["darkwood"]
    og = R["orange"]
    yl = R["yellow"]
    pv = R["pavement"]

    # Contact shadow under tray legs
    c.hline(2, 14, 14, pv[1])
    c.hline(3, 13, 15, pv[2])

    # Angled bamboo folding legs (front & rear depth)
    # Rear leg hints
    c.set(3, 13, wd[2])
    c.set(12, 13, wd[2])
    # Front splayed bamboo legs
    c.set(1, 12, wd[1])
    c.set(2, 12, cd[4])
    c.set(1, 13, cd[5])
    c.set(2, 13, wd[2])
    c.set(1, 14, wd[0])

    c.set(13, 12, cd[4])
    c.set(14, 12, wd[1])
    c.set(13, 13, wd[2])
    c.set(14, 13, cd[3])
    c.set(14, 14, wd[0])

    # --- Bamboo Tray Body (Class A: y=5..10 top surface + y=11 front rim + y=12 skirt) ---
    c.hline(1, 14, 4, wd[1])
    for y in range(5, 12):
        c.set(1, y, wd[1])
        c.set(14, y, wd[1])

    # Tray surface (y=5..10)
    for y in range(5, 11):
        for x in range(2, 14):
            c.set(x, y, cd[5] if (x + y) % 4 != 0 else cd[4])
    # Raised side & back bamboo lip
    c.hline(2, 13, 5, cd[6])
    c.vline(2, 5, 10, cd[6])
    c.vline(13, 5, 10, fw[3])
    # Front tray rim (y=11) & bamboo apron (y=12)
    c.hline(2, 13, 11, cd[6])
    c.set(13, 11, cd[4])
    c.hline(2, 13, 12, fw[2])
    c.set(1, 12, wd[0])
    c.set(14, 12, wd[0])
    c.hline(3, 12, 13, wd[0])

    # --- Prop 1: Open Compact Silver Laptop on left (x=2..9, y=1..10) ---
    # Screen lid (tilted upright, slim Class B upper screen on Class A tray: x=2..9, y=1..5)
    c.hline(3, 8, 1, st[1])
    for y in range(2, 6):
        c.set(2, y, st[1])
        c.set(9, y, st[1])
    # Bright glowing display (asymmetric app window + sidebar, no symmetric eye dots)
    c.rect(3, 2, 8, 5, gl[5])
    c.vline(3, 2, 5, gl[3])  # dark-blue IDE/notes sidebar
    c.rect(4, 2, 7, 4, wh[6])  # crisp white document window
    c.hline(4, 6, 3, gl[4])  # text line
    c.set(8, 2, yl[4])  # warm widget accent
    # Hinge
    c.hline(3, 8, 6, st[2])
    # Keyboard deck (x=2..9, y=7..9)
    c.rect(3, 7, 8, 9, cw[4])
    c.vline(2, 7, 9, st[2])
    c.vline(9, 7, 9, st[2])
    # Dark key matrix + trackpad
    for kx in range(4, 8):
        c.set(kx, 7, st[2])
        c.set(kx, 8, st[3] if kx % 2 else st[2])
    c.set(5, 9, cw[5])
    c.set(6, 9, cw[5])
    c.hline(3, 8, 10, fw[3])  # shadow on bamboo

    # --- Prop 2: Warm Ceramic Coffee Mug (back-right x=10..13, y=2..6) ---
    c.set(11, 1, wh[5])  # wisp of warm steam!
    c.hline(10, 12, 2, br[1])
    c.set(10, 3, wh[6])
    c.set(11, 3, dw[1])  # dark coffee inside
    c.set(12, 3, wh[5])
    c.set(13, 4, wh[4])  # tiny mug handle
    c.set(13, 5, br[2])
    for y in (4, 5):
        c.set(10, y, br[5])
        c.set(11, y, br[4])
        c.set(12, y, br[3])
    c.hline(10, 12, 6, fw[2])

    # --- Prop 3: Golden Croissant on Mini White Saucer (front-right x=10..13, y=7..10) ---
    c.rect(10, 8, 13, 10, wh[5])
    c.set(10, 8, wh[6])
    # Crescent golden croissant
    c.set(10, 8, og[4])
    c.set(11, 7, yl[4])
    c.set(12, 7, og[4])
    c.set(11, 8, og[5])
    c.set(12, 8, og[3])
    c.set(13, 9, og[2])
    c.set(10, 9, og[3])

    return c.save("mo2k-c03-bed-tray-laptop")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-mini-fridge-desk (1x1 = 16x16, Form Class A)
# Pastel-cream rounded personal skincare/beverage mini fridge with chrome handle
# ---------------------------------------------------------------------------
def gen_mini_fridge_desk() -> Path:
    c = Canvas(1, 1)  # 16x16
    cr = R["cream"]
    wh = R["white"]
    st = R["steel"]
    gl = R["glass"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    ch = R["cha"]
    pv = R["pavement"]

    # Ground shadow & cute rounded retro feet
    c.hline(3, 13, 14, pv[1])
    c.hline(4, 13, 15, pv[0])
    c.set(3, 14, st[1])
    c.set(4, 14, st[3])
    c.set(11, 14, st[2])
    c.set(12, 14, st[1])

    # --- Rounded Retro Body (x=2..13, y=1..13) ---
    # Top outline with rounded corners
    c.hline(4, 11, 1, cr[0])
    c.set(3, 2, cr[0])
    c.set(12, 2, cr[0])
    for y in range(3, 13):
        c.set(2, y, cr[0])
        c.set(13, y, ch[0])
    c.set(3, 13, ch[0])
    c.set(12, 13, ch[0])
    c.hline(4, 11, 13, ch[0])

    # Class A 5px deep rounded 3/4 top plane (y=2..5 + y=6 crest)
    c.hline(4, 11, 2, wh[6])
    c.set(11, 2, cr[5])
    for y in range(3, 6):
        for x in range(3, 13):
            if x == 3:
                c.set(x, y, wh[6])
            elif x == 12:
                c.set(x, y, cr[3])
            else:
                c.set(x, y, cr[6] if y < 5 else cr[5])
    # Top-right chrome hinge cap
    c.set(11, 5, st[5])
    c.set(12, 5, st[3])

    # 1px rounded front-top door crest (y=6) + 1px door gasket seam (y=7)
    c.hline(3, 12, 6, wh[6])
    c.set(12, 6, cr[4])
    c.hline(3, 12, 7, cr[2])
    c.set(3, 7, cr[3])

    # Plump curved front door face (y=8..12)
    for y in range(8, 13):
        for x in range(3, 13):
            if x == 3:
                col = wh[6] if y < 11 else cr[6]
            elif x <= 8:
                col = cr[5]
            elif x <= 10:
                col = cr[4]
            else:
                col = cr[3] if x == 11 else cr[2]
            c.set(x, y, col)

    # Tiny gold retro script badge at top center (x=7..8, y=8)
    c.set(7, 8, yl[5])
    c.set(8, 8, yl[3])

    # Vertical chrome latch handle on left of door (x=4..5, y=9..11)
    c.set(4, 9, st[6])
    c.set(4, 10, st[5])
    c.set(4, 11, st[4])
    c.set(5, 10, st[3])  # latch trigger
    c.set(5, 11, cr[2])  # handle shadow

    # Cute rounded skincare viewing window on right-center (x=7..11, y=9..12)
    c.rect(7, 9, 11, 12, cr[1])
    c.rect(8, 9, 10, 11, gl[3])
    # Inside mini fridge: pink skincare serum bottle + mint soda can + diagonal glass glint
    c.set(8, 9, gl[6])   # glass specular reflection
    c.set(8, 10, pk[4])  # pink skincare bottle
    c.set(8, 11, pk[5])
    c.set(10, 10, tl[4])  # chilled mint drink can
    c.set(10, 11, tl[3])
    c.set(9, 11, gl[5])

    return c.save("mo2k-c03-mini-fridge-desk")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-clothes-chair-pile (1x2 = 16x32, Form Class C)
# Wooden bedroom chair realistically draped with a piled hoodie, jeans, and tote bag
# ---------------------------------------------------------------------------
def gen_clothes_chair_pile() -> Path:
    c = Canvas(1, 2)  # 16x32
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    br = R["brick"]
    bl = R["blue"]
    nv = R["navy"]
    cr = R["cream"]
    wh = R["white"]
    pv = R["pavement"]
    md = R["midori"]

    # Ground contact shadow
    c.rect(3, 28, 14, 30, pv[1])
    c.hline(4, 13, 29, pv[0])

    # --- Class C Wooden Bedroom Chair Frame ---
    # Rear legs (higher & darker: y=21..27 at x=4, 11)
    for lx in (4, 11):
        c.vline(lx, 21, 27, wd[1])
        c.set(lx, 22, wd[2])
    # Rear/side stretcher bars
    c.hline(4, 11, 24, wd[1])

    # Front legs (lower & brighter: y=21..29 at x=2..3 and x=12..13)
    for lx in (2, 12):
        c.vline(lx, 21, 29, wd[0])
        c.vline(lx + 1, 21, 29, cd[4])
        c.set(lx + 1, 21, cd[5])
        c.set(lx + 1, 29, wd[0])
    # Front stretcher bar
    c.hline(3, 12, 26, cd[3])
    c.hline(3, 12, 27, wd[1])

    # Visible right corner of wooden seat frame (y=19..21)
    c.rect(2, 19, 13, 20, cd[4])
    c.hline(2, 13, 21, wd[1])
    c.set(2, 19, wd[0])
    c.set(13, 19, wd[0])

    # Peeking top oak backrest rail & left finial post (y=3..7, x=3..12)
    c.hline(4, 11, 3, wd[0])
    c.hline(4, 11, 4, cd[5])
    c.hline(4, 11, 5, cd[3])
    c.vline(3, 4, 8, wd[0])
    c.vline(4, 4, 8, cd[5])
    c.vline(11, 4, 8, cd[3])
    c.vline(12, 4, 8, wd[0])

    # --- Layer 1: Indigo Denim Jeans draped over seat & dangling down front-left (x=2..11, y=15..25) ---
    for y in range(16, 21):
        for x in range(3, 12):
            c.set(x, y, bl[3] if (x + y) % 3 else bl[4])
    # Hanging pant leg over front-left of seat (x=3..8, y=20..25)
    for y in range(20, 25):
        for x in range(3, 9):
            if x == 3 or x == 8:
                c.set(x, y, nv[0])
            else:
                c.set(x, y, bl[3] if x < 6 else nv[2])
    # Rolled light-denim cuff at bottom of pant leg (y=24..25)
    c.hline(4, 7, 24, bl[5])
    c.hline(3, 8, 25, nv[0])
    # Tan leather waist patch & orange stitch accent
    c.set(9, 18, cd[5])
    c.set(10, 18, cd[4])
    c.vline(5, 19, 23, bl[4])  # denim seam highlight

    # --- Layer 2: Cream Canvas Eco Tote Bag slung over right backrest post (x=10..15, y=7..23) ---
    # Shoulder strap hooked over right post (x=11..13, y=6..12)
    c.set(11, 6, cr[5])
    c.set(12, 7, cr[5])
    c.vline(11, 8, 12, cr[3])
    c.vline(13, 8, 12, cr[5])
    c.vline(14, 9, 12, cr[0])
    # Tote bag body hanging on right side (x=10..14, y=13..22)
    for y in range(13, 23):
        for x in range(10, 15):
            if x == 10 or x == 14 or y == 13 or y == 22:
                c.set(x, y, cr[0])
            else:
                c.set(x, y, cr[6] if x == 11 else (cr[5] if x == 12 else cr[4]))
    # Cute green botanical leaf print on the eco-bag!
    c.set(12, 16, md[4])
    c.set(11, 17, md[5])
    c.set(12, 17, md[3])
    c.set(12, 18, md[4])

    # --- Layer 3: Cozy Piled Coral-Terracotta Hoodie draped diagonally over backrest (x=1..12, y=6..18) ---
    # Asymmetric draped hood & folded torso pile (avoids any face-like symmetry!)
    c.hline(5, 9, 5, br[0])
    for y in range(6, 17):
        x0 = 3 if y >= 8 else 4
        x1 = 11 if y <= 13 else 10
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or (y == 6 and x in (4, 10, 11)) or y == 16:
                c.set(x, y, br[0])
            else:
                if y <= 9:
                    col = rd[5] if x <= 7 else rd[4]
                elif y <= 13:
                    col = rd[4] if x <= 6 else (br[4] if x <= 9 else br[3])
                else:
                    col = br[3] if x <= 7 else br[2]
                c.set(x, y, col)

    # Diagonal layered fabric folds (hood draped toward bottom-right, torso folded beneath)
    c.set(5, 8, rd[5])
    c.set(6, 9, br[2])
    c.set(7, 9, br[2])
    c.set(8, 10, br[2])
    c.set(9, 10, br[1])
    c.hline(5, 8, 10, rd[5])
    c.hline(4, 8, 13, br[2])
    c.hline(4, 7, 14, rd[4])
    # Single cream woven neck-label / drawstring aglet tucked cleanly on left collar (no twin eyes!)
    c.set(5, 7, wh[6])
    c.set(4, 11, wh[6])
    c.set(4, 12, wh[5])

    # Dangling left hoodie sleeve with grey/white varsity cuff stripe (x=1..4, y=10..18)
    for y in range(10, 18):
        c.set(1, y, br[0])
        if y == 16:
            c.set(2, y, wh[6])
            c.set(3, y, wh[4])
        else:
            c.set(2, y, rd[4] if y < 16 else rd[5])
            c.set(3, y, br[3] if y < 16 else br[4])
        c.set(4, y, br[1])
    c.hline(1, 3, 18, br[0])

    # Bonus sage knit sock/beanie corner peeking between hoodie and jeans (x=8..10, y=16..17)
    c.set(8, 16, md[5])
    c.set(9, 16, md[4])
    c.set(9, 17, md[3])

    return c.save("mo2k-c03-clothes-chair-pile")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-laundry-bag-studio (1x2 = 16x32, Form Class A)
# Tall cylindrical canvas drawstring laundry hamper bag with striped cuffs and handles
# ---------------------------------------------------------------------------
def gen_laundry_bag_studio() -> Path:
    c = Canvas(1, 2)  # 16x32
    cr = R["cream"]
    kn = R["kinari"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    pk = R["pink"]
    yl = R["yellow"]
    st = R["stone"]
    wd = R["wood"]
    pv = R["pavement"]

    # Ground contact shadow (elliptical base)
    c.hline(3, 13, 29, pv[0])
    c.hline(4, 14, 30, pv[1])

    # Rear webbing handle loop peeking behind top (x=6..9, y=3..5)
    c.hline(6, 9, 3, nv[0])
    c.set(5, 4, nv[0])
    c.set(6, 4, nv[2])
    c.set(9, 4, nv[2])
    c.set(10, 4, nv[0])

    # --- Class A Cylinder Elliptical Top Opening (y=5..10, 6px deep ellipse!) ---
    # Outer rim outline
    c.hline(5, 10, 4, st[0])
    c.set(3, 5, st[0])
    c.set(4, 5, st[0])
    c.set(11, 5, st[0])
    c.set(12, 5, st[0])
    for y in range(6, 10):
        c.set(2, y, st[0])
        c.set(13, y, st[0])

    # Gathered drawstring white/kinari inner liner & colorful peeking laundry!
    c.hline(5, 10, 5, wh[5])
    c.hline(3, 12, 6, wh[6])
    c.hline(3, 12, 7, wh[5])
    c.hline(3, 12, 8, wh[4])
    c.hline(4, 11, 9, kn[3])
    # Colorful clothes peeking inside the cinched drawstring mouth (y=6..8)
    c.set(5, 6, bl[4])
    c.set(6, 6, bl[5])
    c.set(6, 7, bl[3])
    c.set(7, 6, pk[5])
    c.set(8, 6, pk[4])
    c.set(7, 7, wh[6])
    c.set(8, 7, pk[3])
    c.set(9, 6, yl[5])
    c.set(10, 7, yl[4])
    c.set(9, 7, yl[4])
    # Gathered drawstring cinch folds
    c.set(4, 7, kn[2])
    c.set(6, 8, kn[2])
    c.set(9, 8, kn[2])
    c.set(11, 7, kn[2])

    # --- Cylindrical Canvas Body (x=2..13, y=9..28) ---
    # Curvature offset dy(x): cylinder front curves 1px lower in center (x=5..10) than sides (x=3..4, 11..12)
    for y in range(9, 28):
        c.set(2, y, st[0])
        c.set(13, y, st[0])
        for x in range(3, 13):
            dy = 1 if 5 <= x <= 10 else 0
            yc = y - dy
            # Horizontal shading across cylinder: left bright -> mid -> right shadow -> faint rim bounce
            if x in (3, 4):
                shade = 0  # lit left
            elif x in (5, 6, 7):
                shade = 1  # bright-mid
            elif x in (8, 9):
                shade = 2  # mid
            elif x in (10, 11):
                shade = 3  # core shadow
            else:
                shade = 2 if y % 2 == 0 else 3

            # Striped upper cuff (yc in 9..13) & bottom navy base trim (yc >= 25)
            if yc in (9, 11, 13):
                # Navy stripe
                nv_map = [nv[4], nv[3], nv[2], nv[1]]
                col = nv_map[shade]
            elif yc in (10, 12):
                # Cream stripe
                cr_map = [wh[6], cr[6], cr[5], cr[3]]
                col = cr_map[shade]
            elif yc >= 26:
                # Reinforced navy bottom trim
                nv_map = [nv[3], nv[2], nv[1], nv[0]]
                col = nv_map[shade]
            else:
                # Heavy natural oatmeal canvas body
                cv_map = [cr[6], cr[5], cr[4], cr[2]]
                col = cv_map[shade]
                # Subtle diagonal canvas slouch creases
                if (x == 5 and yc == 17) or (x == 6 and yc == 18) or (x == 9 and yc == 22) or (x == 8 and yc == 23):
                    col = cr[3]
                elif (x == 5 and yc == 18) or (x == 6 and yc == 19):
                    col = wh[6]
            c.set(x, y, col)

    # Rounded elliptical cylinder bottom outline (y=28..29)
    c.set(3, 28, st[0])
    c.set(4, 28, nv[1])
    c.set(11, 28, nv[0])
    c.set(12, 28, st[0])
    c.hline(4, 11, 29, st[0])

    # Minimalist woven white label patch on front (x=5..10, y=18..21)
    c.rect(5, 18, 10, 21, wh[5])
    c.hline(5, 9, 18, wh[6])
    c.hline(6, 9, 19, nv[2])  # crisp micro typography bar
    c.set(6, 20, nv[3])
    c.set(8, 20, nv[3])

    # Classic side webbing loop handles on left & right of cylindrical hamper (x=1..2 and x=13..14, y=10..13)
    c.vline(1, 10, 12, nv[0])
    c.set(2, 10, nv[3])
    c.set(2, 12, nv[2])
    c.vline(14, 10, 12, nv[0])
    c.set(13, 10, nv[2])
    c.set(13, 12, nv[1])

    # Neat drawstring toggle & short cotton cord tie at front center (x=7..8, y=9..12)
    c.set(7, 9, wd[4])   # wooden cord lock toggle
    c.set(8, 9, wd[2])
    c.set(7, 10, wh[6])
    c.set(7, 11, wh[5])
    c.set(8, 10, kn[3])

    return c.save("mo2k-c03-laundry-bag-studio")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-curtain-blackout (2x3 = 32x48, Form Class C)
# Heavy pleated deep-navy blackout bedroom drapes hanging cleanly from a matte-black rod
# ---------------------------------------------------------------------------
def gen_curtain_blackout() -> Path:
    c = Canvas(2, 3)  # 32x48
    nv = R["navy"]
    tl = R["tile"]
    kr = R["kuro"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    pv = R["pavement"]

    # Soft floor contact shadow at hem (y=45..46)
    c.hline(3, 14, 46, pv[1])
    c.hline(17, 29, 46, pv[1])
    c.hline(4, 28, 45, pv[2])

    # --- Center Window Peeking Behind Drapes (x=13..18, y=6..41) ---
    # Gives strong studio-bedroom context & contrast so the navy blackout drapes read instantly!
    c.rect(13, 6, 18, 39, cw[3])
    # Night/twilight window glass & sheer white inner voile curtain folds
    for y in range(7, 38):
        c.set(14, y, wh[5] if y % 2 == 0 else cw[5])
        c.set(15, y, gl[6] if y < 22 else wh[6])
        c.set(16, y, cw[4])
        c.set(17, y, wh[5])
    # Horizontal window mullion bar at y=21 & window sill at y=38..39
    c.hline(14, 17, 21, cw[2])
    c.hline(13, 18, 38, wh[6])
    c.hline(13, 18, 39, cw[2])
    # Sheer inner curtain continuing softly below sill (y=40..43)
    for y in range(40, 44):
        c.set(14, y, cw[4])
        c.set(15, y, wh[5])
        c.set(16, y, cw[3])
        c.set(17, y, wh[4])

    # --- Matte-Black Iron Curtain Rod & Finials (x=1..30, y=3..5) ---
    # Round left & right finials
    c.rect(1, 3, 2, 5, kr[0])
    c.set(1, 3, kr[3])
    c.set(2, 4, kr[2])
    c.rect(29, 3, 30, 5, kr[0])
    c.set(29, 3, kr[3])
    c.set(30, 4, kr[1])
    # Rod bar
    c.hline(3, 28, 3, kr[3])
    c.hline(3, 28, 4, kr[1])
    c.hline(3, 28, 5, kr[0])
    # Center bracket
    c.vline(15, 2, 5, kr[2])
    c.vline(16, 2, 5, kr[0])

    # --- Heavy Pleated Deep-Navy Blackout Drape Panels ---
    # Left panel x=3..14 (12px wide: 3 lush rounded pleats, each 4px wide)
    # Right panel x=17..28 (12px wide: 3 lush rounded pleats, each 4px wide)
    # Pleat profile per 4px column (0, 1, 2, 3):
    #   0: rising left slope (nv[3])
    #   1: bright forward crest (nv[4] / nv[5] near top-left)
    #   2: shaded right slope (nv[2])
    #   3: deep blackout recess trough (nv[1] / nv[0])
    def draw_panel(x_start: int, is_right_panel: bool) -> None:
        for dx in range(12):
            x = x_start + dx
            phase = dx % 4
            pleat_idx = dx // 4
            # 3/4 sinusoidal S-wave top & bottom hem!
            # Forward crests (phase 1, 2) dip 1px lower at bottom hem & arch up over rod!
            top_y = 2 if phase in (1, 2) else 3
            bot_y = 45 if phase in (1, 2) else 44

            # Top header pleat over rod + silver/gunmetal grommet ring at y=4
            c.set(x, top_y, nv[0])
            for y in range(top_y + 1, bot_y):
                if y == 4 and phase in (1, 2):
                    # Matte gunmetal grommet ring around the black rod
                    c.set(x, y, st[4] if phase == 1 else kr[1])
                    continue

                # Base pleat shading (uninterrupted luxurious heavy blackout fabric fall)
                if dx == 0:
                    col = nv[0]  # outer left border
                elif dx == 11:
                    col = nv[0]  # outer right border
                elif phase == 0:
                    col = nv[3] if (not is_right_panel and y < 32) else nv[2]
                elif phase == 1:
                    # Lit crest — warm top-left falloff + soft inner window edge rim-light
                    if y < 16 and (not is_right_panel or pleat_idx == 0):
                        col = nv[5] if y < 10 else nv[4]
                    elif (not is_right_panel and pleat_idx == 2 and y < 28):
                        col = tl[4]  # subtle window rim sheen on inner pleat!
                    else:
                        col = nv[4] if y < 35 else nv[3]
                elif phase == 2:
                    col = nv[2] if y < 37 else nv[1]
                else:
                    col = nv[1] if y < 28 else nv[0]

                # Weighted bottom blackout hem stitch (3px above bot_y)
                if y == bot_y - 3 and dx not in (0, 11) and phase in (1, 2):
                    col = nv[2] if phase == 1 else nv[1]

                c.set(x, y, col)

            # Bottom S-wave hem outline
            c.set(x, bot_y, nv[0])

    draw_panel(3, is_right_panel=False)
    draw_panel(17, is_right_panel=True)

    return c.save("mo2k-c03-curtain-blackout")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-rug-bedside-fluff (2x1 = 32x16, Form Class A)
# Flat floor-layer fluffy cream sheepskin-style soft bedside rug with organic curved edge
# ---------------------------------------------------------------------------
def gen_rug_bedside_fluff() -> Path:
    c = Canvas(2, 1)  # 32x16
    cr = R["cream"]
    wh = R["white"]
    kn = R["kinari"]
    st = R["stone"]

    # Organic asymmetric plush cloud/sheepskin pelt silhouette in 3/4 floor perspective
    # Soft 3-scallop fleece contour (avoids rigid peanut symmetry!)
    spans: dict[int, list[tuple[int, int]]] = {
        2: [(7, 13), (18, 24)],
        3: [(4, 27)],
        4: [(3, 28)],
        5: [(2, 29)],
        6: [(2, 30)],
        7: [(2, 30)],
        8: [(2, 29)],
        9: [(2, 29)],
        10: [(3, 28)],
        11: [(4, 27)],
        12: [(5, 13), (15, 26)],
        13: [(7, 11), (18, 24)],
    }

    mask: set[tuple[int, int]] = set()
    for y, segs in spans.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                mask.add((x, y))
    mask.add((14, 12))

    # Soft floor contact shadow 1px below bottom-most fleece pixels (warm low-contrast floor shadow)
    for (x, y) in list(mask):
        if (x, y + 1) not in mask and y >= 9:
            c.set(x, y + 1, st[3])

    # Render fluffy fleece body + soft 1px plush pile thickness on front edge
    for (x, y) in sorted(mask):
        is_top = (x, y - 1) not in mask
        is_bot = (x, y + 1) not in mask
        is_left = (x - 1, y) not in mask
        is_right = (x + 1, y) not in mask

        if is_bot:
            # Soft warm wool pile front edge (low-contrast floor-friendly outline)
            col = kn[1] if x > 16 else cr[2]
        elif is_right:
            col = cr[2]
        elif is_top or is_left:
            col = cr[4] if (x + y) % 3 == 0 else cr[5]
        else:
            # Fluffy 2-3px curly sheepskin tufts inside
            col = cr[6] if (x + y < 24) else cr[5]

        c.set(x, y, col)

    # Hand-placed curly wool tuft highlights & cozy dimples (2~3px clusters, NO noisy 1px checkerboard)
    tufts_bright = [
        (6, 4), (7, 4), (6, 5),
        (10, 5), (11, 5), (10, 6),
        (5, 8), (6, 8), (7, 9),
        (13, 6), (14, 6), (14, 7),
        (18, 4), (19, 4), (18, 5),
        (23, 5), (24, 5), (23, 6),
        (20, 8), (21, 8), (21, 9),
        (11, 9), (12, 9), (25, 8), (26, 8),
    ]
    tufts_shade = [
        (8, 5), (8, 6),
        (12, 7), (13, 8),
        (7, 10), (8, 10),
        (16, 6), (17, 7),
        (20, 6), (21, 6),
        (24, 7), (25, 7),
        (19, 10), (20, 10),
        (24, 10), (15, 9),
    ]
    for tx, ty in tufts_bright:
        if (tx, ty) in mask:
            c.set(tx, ty, wh[6])
    for tx, ty in tufts_shade:
        if (tx, ty) in mask:
            c.set(tx, ty, kn[3] if tx < 18 else cr[4])

    return c.save("mo2k-c03-rug-bedside-fluff")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-wall-poster-set (2x2 = 32x32, Form Class B)
# Three casually taped indie movie and retro concert posters arranged on a bedroom wall
# ---------------------------------------------------------------------------
def gen_wall_poster_set() -> Path:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["stone"]
    kr = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    tl = R["teal"]
    og = R["orange"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    fl = R["foliage"]

    # --- Poster 1 (Left, x=2..14, y=3..23): Vertical Indie Sunset Cinema Poster (Class B slim 1px paper!) ---
    # 1px subtle wall drop-shadow on right & bottom (gives crisp 1px paper depth without brick roof!)
    c.vline(15, 4, 24, st[2])
    c.hline(3, 15, 24, st[2])

    # Vintage cream paper border (x=2..14, y=3..23)
    c.outline_rect(2, 3, 14, 23, cr[6], st[1])
    c.hline(3, 13, 4, wh[6])  # paper top-left catchlight
    c.vline(3, 4, 22, wh[6])

    # Artwork frame inside Poster 1 (x=4..12, y=5..17): Warm Indie Film Sunset Over Sea + Two Silhouettes
    c.rect(4, 5, 12, 8, pk[4])     # upper twilight pink sky
    c.hline(4, 12, 5, pk[3])
    c.rect(4, 9, 12, 11, og[4])    # warm sunset horizon
    c.hline(4, 12, 11, og[5])
    # Big glowing golden indie sun
    c.rect(7, 8, 9, 10, yl[5])
    c.set(8, 7, yl[5])
    # Deep teal/navy sea & reflection (y=12..17)
    c.rect(4, 12, 12, 14, tl[2])
    c.rect(4, 15, 12, 17, nv[1])
    c.hline(7, 9, 12, yl[4])       # sun shimmer on water
    c.set(8, 14, og[4])
    # Two tiny indie movie protagonist silhouettes standing on shore (x=6, x=10 at y=14..17)
    c.vline(6, 14, 17, kr[0])
    c.set(6, 13, kr[1])
    c.vline(10, 15, 17, kr[0])
    c.set(10, 14, kr[1])

    # Movie title & credit typography block at bottom of Poster 1 (y=19..21)
    c.hline(5, 11, 19, kr[2])
    c.set(8, 19, rd[3])
    c.hline(6, 10, 21, st[3])

    # Slightly curled bottom-right paper corner on Poster 1!
    c.set(13, 22, wh[6])
    c.set(14, 23, st[2])

    # Diagonal pastel yellow washi-tape strips on top-left & top-right corners!
    for dx, dy in ((0, 1), (1, 0), (1, 1), (2, 0)):
        c.set(1 + dx, 2 + dy, yl[4] if dy else yl[5])
    for dx, dy in ((0, 0), (1, 0), (1, 1), (2, 1)):
        c.set(13 + dx, 2 + dy, yl[5] if dx == 0 else yl[4])

    # --- Poster 2 (Top-Right, x=17..29, y=2..15): Dark Retro Rock/Vinyl Band Concert Poster ---
    c.vline(30, 3, 16, st[2])
    c.hline(18, 30, 16, st[2])
    c.outline_rect(17, 2, 29, 15, kr[1], kr[0])

    # Bold crimson header band ("LIVE TOUR")
    c.hline(19, 27, 4, rd[4])
    c.set(21, 4, cr[6])
    c.set(25, 4, cr[6])

    # Iconic geometric mustard & cream vinyl record / electric lightning motif (y=6..12)
    for y in range(6, 12):
        for x in range(20, 27):
            dist = abs(x - 23) + abs(y - 8.5)
            if dist <= 1.6:
                c.set(x, y, rd[4])
            elif dist <= 3.6:
                c.set(x, y, yl[4] if x <= 23 else og[4])
    c.set(23, 8, cr[6])  # record spindle hole
    # Diagonal white/yellow guitar neck / lightning slash across vinyl
    c.set(26, 6, yl[5])
    c.set(25, 7, wh[6])
    c.set(21, 11, yl[5])
    c.hline(19, 27, 13, cr[5])

    # Mint-teal diagonal washi tape on top corners of Poster 2
    c.set(17, 2, tl[5])
    c.set(18, 1, tl[5])
    c.set(18, 2, tl[4])
    c.set(28, 1, tl[5])
    c.set(29, 2, tl[4])
    c.set(28, 2, tl[5])

    # --- Poster 3 (Bottom-Right, x=18..29, y=18..29): Modernist Bauhaus / Botanical Art Print ---
    c.vline(30, 19, 30, st[2])
    c.hline(19, 30, 30, st[2])
    c.outline_rect(18, 18, 29, 29, cw[5], cw[1])
    c.hline(19, 28, 19, wh[6])
    # Cobalt blue arch + terracotta circle + green monstera leaf inside
    c.rect(20, 21, 27, 27, bl[4])
    c.hline(21, 26, 20, bl[4])
    c.rect(24, 21, 26, 23, og[4])
    c.set(25, 22, yl[5])
    # Botanical leaf sprig
    c.set(21, 26, fl[4])
    c.set(22, 25, fl[5])
    c.set(22, 24, fl[6])
    c.set(23, 25, fl[4])
    c.set(23, 26, fl[3])
    # Top-center coral masking tape piece holding Poster 3!
    c.rect(23, 17, 24, 18, pk[4])
    c.set(23, 17, pk[5])

    # --- Bonus Mini Polaroid Snapshot casually taped at bottom-center (x=10..15, y=22..29) ---
    c.vline(16, 23, 30, st[2])
    c.hline(11, 16, 30, st[2])
    c.outline_rect(10, 22, 15, 29, wh[6], cw[1])
    # Tiny sky+grass snapshot inside Polaroid (x=11..14, y=23..26), thick white Polaroid chin at y=27..28
    c.rect(11, 23, 14, 24, bl[5])
    c.set(13, 23, wh[6])
    c.rect(11, 25, 14, 26, fl[4])
    c.set(12, 25, pk[4])  # tiny person/flower in photo
    c.hline(11, 14, 27, wh[6])
    c.hline(11, 14, 28, cw[5])
    # Tiny blue tape at top of Polaroid
    c.set(12, 21, bl[4])
    c.set(13, 22, bl[5])

    return c.save("mo2k-c03-wall-poster-set")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-plant-window-sill (2x1 = 32x16, Form Class C)
# Three tiny terracotta and pastel ceramic pots holding plump succulents and cactus on a tray
# ---------------------------------------------------------------------------
def gen_plant_window_sill() -> Path:
    c = Canvas(2, 1)  # 32x16
    cd = R["cedar"]
    wd = R["wood"]
    br = R["brick"]
    cr = R["cream"]
    wh = R["white"]
    pk = R["pink"]
    tl = R["teal"]
    md = R["midori"]
    fl = R["foliage"]
    gn = R["green"]
    yl = R["yellow"]
    sl = R["soil"]
    pv = R["pavement"]

    # Ground/windowsill contact shadow
    c.hline(3, 29, 15, pv[1])
    c.set(29, 14, pv[1])

    # --- Long Slim Bamboo/Oak Windowsill Saucer Tray (x=2..29, y=10..14) ---
    c.hline(3, 28, 10, wd[1])   # back rim outer outline
    c.hline(3, 28, 11, cd[4])   # back raised bamboo rim (3/4 depth!)
    c.set(2, 11, wd[0])
    c.set(29, 11, wd[0])
    c.hline(3, 28, 12, wd[2])   # recessed tray interior shadow
    c.set(2, 12, wd[0])
    c.set(29, 12, wd[0])
    c.hline(2, 29, 13, cd[5])   # front raised bamboo rim crest
    c.set(2, 13, wd[0])
    c.set(29, 13, wd[0])
    c.hline(3, 28, 14, wd[1])   # tray bottom edge

    # ===================================================================
    # Pot 1 (Left, x=4..10): Plump Blue-Green Echeveria Rosette in Terracotta Pot
    # ===================================================================
    # Terracotta mini pot (x=4..10, y=8..12)
    c.hline(4, 10, 8, br[0])
    c.hline(5, 9, 8, br[5])     # pot rim highlight
    c.set(4, 9, br[0])
    c.set(5, 9, br[5])
    c.set(6, 9, br[4])
    c.set(7, 9, br[4])
    c.set(8, 9, br[3])
    c.set(9, 9, br[2])
    c.set(10, 9, br[0])
    for y in (10, 11):
        c.set(5, y, br[0])
        c.set(6, y, br[5] if y == 10 else br[4])
        c.set(7, y, br[4] if y == 10 else br[3])
        c.set(8, y, br[2])
        c.set(9, y, br[0])
    c.hline(6, 8, 12, br[0])

    # Plump layered Echeveria succulent rosette (x=4..10, y=3..8)
    # Outer dark foliage/teal outline petals
    rosette = [
        (6, 3, tl[5]), (7, 3, md[6]), (8, 3, tl[4]),
        (5, 4, tl[5]), (6, 4, md[6]), (7, 4, pk[4]), (8, 4, tl[4]), (9, 4, tl[2]),
        (4, 5, tl[4]), (5, 5, tl[5]), (6, 5, tl[3]), (7, 5, md[6]), (8, 5, tl[5]), (9, 5, tl[3]), (10, 5, tl[1]),
        (4, 6, tl[2]), (5, 6, md[5]), (6, 6, tl[5]), (7, 6, tl[2]), (8, 6, md[5]), (9, 6, tl[2]), (10, 6, tl[1]),
        (5, 7, tl[1]), (6, 7, tl[4]), (7, 7, md[5]), (8, 7, tl[3]), (9, 7, tl[1]),
    ]
    # Base silhouette outline
    for rx, ry, _ in rosette:
        for nx, ny in ((rx - 1, ry), (rx + 1, ry), (rx, ry - 1)):
            if ny <= 7 and c.get(nx, ny)[3] == 0:
                c.set(nx, ny, tl[0])
    for rx, ry, col in rosette:
        c.set(rx, ry, col)
    # Pink-blushed succulent tips!
    c.set(5, 3, pk[4])
    c.set(9, 3, pk[3])

    # ===================================================================
    # Pot 2 (Center, x=13..18): Round Ribbed Cactus with Blooming Pink Flower in Cream Ceramic Pot
    # ===================================================================
    # Rounded pastel-cream ceramic pot (x=13..18, y=8..12)
    c.hline(13, 18, 8, sl[1])   # dark potting soil peeking under cactus
    for y in range(9, 12):
        c.set(12, y, cr[0])
        c.set(13, y, wh[6])
        c.set(14, y, cr[6])
        c.set(15, y, cr[5])
        c.set(16, y, cr[5])
        c.set(17, y, cr[3])
        c.set(18, y, cr[2])
        c.set(19, y, cr[0])
    c.hline(13, 18, 12, cr[0])
    # Tiny hand-painted mustard polka dots on cream pot
    c.set(14, 10, yl[4])
    c.set(17, 10, yl[3])

    # Plump round ribbed barrel/bunny cactus (x=13..18, y=3..8)
    for y in range(4, 9):
        for x in range(13, 19):
            if (x in (13, 18)) and y == 4:
                continue
            if x == 13 or x == 18:
                c.set(x, y, fl[1])
            elif x == 14:
                c.set(x, y, fl[6] if y < 7 else fl[5])
            elif x == 15:
                c.set(x, y, fl[4])  # rib groove
            elif x == 16:
                c.set(x, y, fl[5])  # center rib
            else:
                c.set(x, y, fl[3])
    c.hline(14, 17, 3, fl[1])
    # Tiny pale cactus spines
    c.set(14, 5, cr[6])
    c.set(16, 6, cr[6])
    c.set(17, 4, cr[5])

    # Cute blooming coral-pink flower crown on top of cactus (x=14..17, y=1..3)
    c.set(15, 1, pk[4])
    c.set(16, 1, pk[3])
    c.set(14, 2, pk[5])
    c.set(15, 2, yl[5])  # golden pollen center!
    c.set(16, 2, pk[4])
    c.set(17, 2, pk[2])
    c.set(15, 3, pk[4])
    c.set(16, 3, pk[3])

    # ===================================================================
    # Pot 3 (Right, x=21..27): Striped Zebra Haworthia + Trailing Pearls in Dusty-Pink Pot
    # ===================================================================
    # Dusty-rose ceramic mini pot (x=21..27, y=8..12)
    c.hline(22, 26, 8, sl[1])
    for y in range(9, 12):
        c.set(21, y, pk[0])
        c.set(22, y, pk[5])
        c.set(23, y, pk[4])
        c.set(24, y, pk[4])
        c.set(25, y, pk[3])
        c.set(26, y, pk[2])
        c.set(27, y, pk[0])
    c.hline(22, 26, 12, pk[0])

    # Upright spiky Zebra Haworthia blades (x=21..27, y=2..8)
    # Left blade (leaning slightly left)
    c.set(22, 3, gn[1])
    c.set(21, 4, gn[1])
    c.set(22, 4, gn[4])
    c.set(22, 5, md[6])  # zebra stripe!
    c.set(21, 5, gn[1])
    c.set(22, 6, gn[3])
    c.set(23, 6, gn[2])
    c.set(22, 7, md[6])  # zebra stripe!
    c.set(23, 7, gn[3])

    # Tall center blade (y=1..8)
    c.set(24, 1, gn[1])
    c.set(24, 2, fl[6])
    c.set(25, 2, gn[1])
    c.set(23, 3, gn[1])
    c.set(24, 3, gn[4])
    c.set(25, 3, gn[2])
    c.set(24, 4, md[6])  # zebra stripe!
    c.set(25, 4, gn[3])
    c.set(24, 5, gn[3])
    c.set(25, 5, gn[2])
    c.set(24, 6, md[6])  # zebra stripe!
    c.set(25, 6, gn[2])
    c.set(24, 7, gn[3])
    c.set(25, 7, gn[1])

    # Right blade (leaning right)
    c.set(27, 3, gn[1])
    c.set(26, 4, gn[4])
    c.set(27, 4, gn[2])
    c.set(28, 4, gn[0])
    c.set(26, 5, md[6])  # zebra stripe!
    c.set(27, 5, gn[2])
    c.set(28, 5, gn[0])
    c.set(26, 6, gn[3])
    c.set(27, 6, gn[1])
    c.set(26, 7, gn[2])

    # Two cute trailing string-of-pearls beads spilling over front-left of pink pot!
    c.set(23, 9, fl[6])
    c.set(23, 10, fl[5])
    c.set(22, 11, fl[6])

    return c.save("mo2k-c03-plant-window-sill")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x nearest-neighbor inspection grid at c03_b09/preview_4x.png."""
    from PIL import ImageDraw

    cols = 5
    rows = 2
    cell_w, cell_h = 230, 230
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (28, 32, 42, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        c_idx = idx % cols
        r_idx = idx // cols
        x0 = c_idx * cell_w
        y0 = r_idx * cell_h
        # Dual-tone checker/slate card so both light & dark outlines are easy to inspect
        draw.rectangle(
            [x0 + 6, y0 + 24, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(56, 62, 76, 255),
            outline=(88, 96, 116, 255),
        )
        im = Image.open(p).convert("RGBA")
        w, h = im.size
        short = p.stem.replace("mo2k-c03-", "")
        draw.text((x0 + 8, y0 + 6), f"{idx + 1}. {short} ({w}x{h})", fill=(235, 240, 250, 255))
        scaled = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - scaled.width) // 2
        py = y0 + 24 + ((cell_h - 30) - scaled.height) // 2
        sheet.alpha_composite(scaled, (px, py))

    out = HERE / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    generators = [
        gen_sofabed_compact,
        gen_folding_table_low,
        gen_bed_tray_laptop,
        gen_mini_fridge_desk,
        gen_clothes_chair_pile,
        gen_laundry_bag_studio,
        gen_curtain_blackout,
        gen_rug_bedside_fluff,
        gen_wall_poster_set,
        gen_plant_window_sill,
    ]
    paths = [fn() for fn in generators]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} sprites into {PIECES_DIR}")
    print(f"Rendered 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
