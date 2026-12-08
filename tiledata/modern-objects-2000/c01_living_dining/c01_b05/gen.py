#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2,000
Category: c01_living_dining / Batch: c01_b05 (장식장·책장·벽난로·수납장 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, no #000000)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols = []
        for h in hex_list:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c01-bookcase-tall (2x3 = 32x48, Class A)
# Tall 5-shelf warm oak bookcase packed with colorful books, bookends, and small trailing ivy plant
# ---------------------------------------------------------------------------
def draw_bookcase_tall() -> Path:
    c = Canvas(2, 3)  # 32x48
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sh = R["ink"][0]

    # Ground shadow (bottom-right)
    c.rect(4, 46, 30, 47, sh)
    c.p(3, 46, sh)
    c.vline(30, 10, 46, sh)  # subtle 1px cast wall/drop shadow on right bottom? Keep only grounded base!
    # Wait: keep drop shadow strictly grounded at bottom so cabinet silhouette stays vertical straight!
    c.rect(30, 10, 30, 43, (0, 0, 0, 0))
    c.vline(30, 44, 46, sh)

    # Outer straight vertical cabinet silhouette: x=2..29, y=2..45
    c.rect(2, 2, 29, 45, wd[0])

    # Top horizontal 6px plane (y=2..7) + front highlight (y=8) + fascia (y=9) + eave (y=10)
    c.hline(3, 28, 2, wd[2])
    c.rect(3, 3, 28, 7, ced[4])
    # Top-left warm illumination gradient & wood grain on horizontal top
    c.rect(3, 3, 18, 5, ced[5])
    c.hline(5, 11, 4, ced[6])
    c.hline(14, 20, 6, ced[3])
    c.hline(7, 13, 6, ced[4])
    # Crisp 1px front bevel highlight & cornice
    c.hline(3, 28, 8, ced[6])
    c.p(28, 8, ced[5])
    c.hline(3, 28, 9, ced[3])
    c.hline(3, 20, 9, ced[4])

    # Vertical side stiles (x=2..4 left, x=27..29 right)
    c.vline(3, 3, 44, ced[5])
    c.vline(4, 9, 44, ced[3])
    c.vline(27, 9, 44, ced[2])
    c.vline(28, 3, 44, ced[3])

    # Interior dark recess (x=5..26, y=10..43)
    c.rect(5, 10, 26, 43, dw[1])
    c.hline(5, 26, 10, dw[0])  # eave shadow

    # 5 shelf compartments: shelves at y=16, 23, 30, 37, and base plinth y=44..45
    shelf_ys = [16, 23, 30, 37]
    for sy in shelf_ys:
        c.hline(4, 27, sy, ced[5])      # lit 3/4 shelf front-top edge
        c.hline(21, 27, sy, ced[4])
        c.hline(5, 26, sy + 1, wd[2])   # shelf thickness
        c.hline(5, 26, sy + 2, dw[0])   # under-shelf eave shadow

    # Base plinth & feet (y=44..46)
    c.hline(3, 28, 44, ced[4])
    c.hline(20, 28, 44, ced[3])
    c.hline(3, 28, 45, wd[2])
    # Corner feet blocks
    c.rect(3, 45, 5, 46, wd[1])
    c.rect(26, 45, 28, 46, wd[1])
    c.hline(3, 5, 46, wd[0])
    c.hline(26, 28, 46, wd[0])

    # Helper to draw an upright book with 3/4 visible page top
    def book(x: int, w: int, y_top: int, y_bot: int, ramp: list, band_c: tuple | None = None) -> None:
        page_c = R["cream"][5]
        c.hline(x, x + w - 1, y_top, page_c)
        if w >= 2:
            c.p(x + w - 1, y_top, R["cream"][4])
        for yy in range(y_top + 1, y_bot + 1):
            c.p(x, yy, ramp[4])
            if w == 2:
                c.p(x + 1, yy, ramp[2])
            elif w >= 3:
                for xx in range(x + 1, x + w - 1):
                    c.p(xx, yy, ramp[3])
                c.p(x + w - 1, yy, ramp[1])
        if band_c is not None and y_bot - y_top >= 3:
            c.hline(x, x + max(0, w - 2), y_top + 2, band_c)

    yel = R["yellow"]
    red = R["red"]
    nav = R["navy"]
    tea = R["teal"]
    grn = R["green"]
    blu = R["blue"]
    crm = R["cream"]
    mapl = R["maple"]
    org = R["orange"]

    # Bay 1 (y=10..15)
    book(5, 2, 11, 15, nav, yel[4])
    book(7, 3, 11, 15, red, crm[5])
    book(10, 2, 12, 15, crm, nav[3])
    book(12, 2, 11, 15, tea, yel[4])
    # Brass L-bookend
    c.vline(14, 13, 15, yel[4])
    c.p(15, 15, yel[3])
    # Small blue ceramic round pot on shelf 1
    c.rect(18, 13, 20, 15, blu[3])
    c.p(18, 13, blu[5])
    c.hline(18, 20, 12, blu[4])

    # Bay 2 (y=18..22)
    book(5, 3, 18, 22, grn, crm[5])
    book(8, 2, 19, 22, yel, wd[2])
    book(10, 2, 18, 22, mapl, yel[4])
    book(12, 3, 18, 22, blu, crm[5])
    book(15, 2, 19, 22, org)
    # Leaning book
    c.p(18, 19, crm[5])
    c.p(18, 20, tea[4]); c.p(19, 20, tea[3])
    c.p(19, 21, tea[4]); c.p(20, 21, tea[2])
    c.p(20, 22, tea[3])
    # Brass sphere bookend
    c.rect(22, 21, 23, 22, yel[3])
    c.p(22, 21, yel[5])

    # Bay 3 (y=25..29) - mix horizontal stacked art books + upright volumes
    # Horizontal stack on left (x=5..12)
    c.hline(5, 12, 28, nav[3]); c.hline(5, 11, 29, nav[2]); c.p(12, 29, crm[5])
    c.hline(6, 12, 27, red[4]); c.p(12, 27, crm[5])
    c.hline(6, 11, 26, crm[5])
    # Upright books on right (x=15..26)
    book(15, 2, 25, 29, wd, yel[4])
    book(17, 3, 25, 29, tea, crm[5])
    book(20, 2, 26, 29, red)
    book(22, 2, 25, 29, nav, yel[4])
    book(24, 2, 25, 29, crm, red[3])

    # Bay 4 (y=32..36)
    book(5, 2, 32, 36, mapl, crm[5])
    book(7, 2, 33, 36, blu, yel[4])
    book(9, 3, 32, 36, crm, nav[3])
    book(12, 2, 32, 36, grn)
    book(14, 2, 33, 36, org, crm[5])
    book(16, 3, 32, 36, nav, yel[4])
    # Small framed mini-art / clock in bay 4 right
    c.box(21, 33, 25, 36, yel[3], crm[5])
    c.p(23, 34, nav[2])

    # Bay 5 (y=39..43) - heavy encyclopedias & woven box
    book(5, 3, 39, 43, nav, yel[4])
    book(8, 3, 39, 43, nav, yel[4])
    book(11, 3, 39, 43, mapl, yel[4])
    book(14, 2, 40, 43, ced, crm[5])
    # Small woven storage bin on bottom right (x=18..25, y=40..43)
    strw = R["straw"]
    c.rect(18, 40, 25, 43, strw[2])
    for xx in range(18, 26):
        for yy in range(40, 44):
            if (xx + yy) % 2 == 0:
                c.p(xx, yy, strw[3])
    c.hline(18, 25, 40, strw[4])
    c.hline(21, 22, 41, dw[1])  # handle slot

    # Clean woodgrain highlights on top-left of top slab so 6px horizontal oak plane reads unmistakably
    c.hline(5, 13, 4, ced[6])
    c.hline(9, 17, 5, ced[5])
    c.hline(6, 12, 6, ced[4])

    # Small trailing ivy plant on top-right corner (x=21..29)
    brk = R["brick"]
    fol = R["foliage"]
    # Contact shadow on oak top
    c.hline(21, 26, 6, ced[2])
    # Terracotta pot (x=22..25, y=2..5)
    c.hline(21, 26, 2, brk[5])
    c.p(26, 2, brk[3])
    c.rect(22, 3, 25, 5, brk[4])
    c.vline(22, 3, 5, brk[5])
    c.vline(25, 3, 5, brk[2])
    # Trailing ivy crown & cascade down upper-right side
    ivy_pts = [
        (21, 1, fol[4]), (22, 0, fol[5]), (23, 0, fol[6]), (24, 0, fol[4]), (25, 1, fol[3]),
        (20, 2, fol[5]), (22, 1, fol[6]), (23, 1, fol[4]), (24, 1, fol[5]), (26, 1, fol[4]),
        (26, 3, fol[5]), (27, 2, fol[4]), (27, 3, fol[3]), (28, 4, fol[5]),
        (26, 5, fol[3]), (27, 5, fol[5]), (28, 5, fol[2]),
        (25, 7, fol[4]), (26, 6, fol[5]), (27, 7, fol[3]), (28, 7, fol[4]),
        (26, 8, fol[2]), (27, 9, fol[5]), (28, 8, fol[3]), (29, 9, fol[2]),
        (26, 10, fol[4]), (27, 11, fol[3]), (28, 10, fol[5]),
        (27, 12, fol[4]), (28, 13, fol[2]), (27, 14, fol[5]),
    ]
    for ix, iy, ic in ivy_pts:
        c.p(ix, iy, ic)

    return c.save("mo2k-c01-bookcase-tall")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-display-vitrine (2x3 = 32x48, Class A)
# Tall glass-door collector display cabinet with warm LED downlight illuminating miniature models and trophies
# ---------------------------------------------------------------------------
def draw_display_vitrine() -> Path:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]
    ced = R["cedar"]
    gls = R["glass"]
    yel = R["yellow"]
    crm = R["cream"]
    sh = R["ink"][0]

    # Ground shadow
    c.rect(4, 46, 30, 47, sh)
    c.p(3, 46, sh)
    c.vline(30, 44, 46, sh)

    # Outer straight vertical cabinet frame (x=2..29, y=2..45)
    c.rect(2, 2, 29, 45, kur[0])

    # Deep 6px horizontal dark-walnut & steel top plane (y=2..7)
    c.hline(3, 28, 2, kur[2])
    c.rect(3, 3, 28, 7, dw[4])
    c.rect(4, 3, 19, 5, dw[5])
    c.hline(6, 15, 4, wd[4])
    c.hline(17, 25, 6, dw[3])
    # Crisp 1px front bevel highlight (y=8) + steel header rail (y=9)
    c.hline(3, 28, 8, ced[4])
    c.hline(4, 18, 8, ced[5])
    c.hline(3, 28, 9, kur[2])

    # Vertical matte-black steel pillars (x=2..3 left, x=28..29 right)
    c.vline(3, 3, 43, kur[3])
    c.vline(28, 3, 43, kur[2])

    # Illuminated collector backdrop (x=4..27, y=10..37)
    # Warm LED glow gradient from top down
    c.rect(4, 10, 27, 13, crm[2])
    c.rect(4, 14, 27, 21, R["stone"][2])
    c.rect(4, 22, 27, 30, R["pavement"][2])
    c.rect(4, 31, 27, 37, R["pavement"][1])

    # Warm LED ceiling strip at y=10
    c.hline(5, 26, 10, yel[5])
    c.p(5, 10, crm[4]); c.p(26, 10, crm[4])
    c.hline(6, 13, 11, crm[5])
    c.hline(18, 25, 11, crm[5])

    # Glass shelves at y=19 and y=28
    for sy in (19, 28):
        c.hline(4, 27, sy, gls[6])
        c.hline(19, 27, sy, gls[5])
        c.hline(4, 27, sy + 1, gls[2])

    # --- Shelf 1 Collectibles (y=12..18): Gold Trophy + Mecha Figure ---
    # Golden cup trophy (x=6..11)
    c.hline(7, 10, 18, dw[3])          # wood base
    c.hline(8, 9, 17, yel[3])          # stem
    c.rect(7, 13, 10, 16, yel[4])      # cup body
    c.vline(7, 13, 15, yel[5])         # bright gold specular
    c.p(8, 13, crm[6])
    c.vline(10, 14, 16, yel[2])
    c.p(6, 14, yel[4]); c.p(11, 14, yel[3])  # cup handles

    # Mini Mecha / Robot Model (x=18..24, y=12..18)
    wht = R["white"]
    blu = R["blue"]
    red = R["red"]
    c.hline(19, 20, 12, yel[4])        # V-fin antenna
    c.rect(20, 12, 21, 13, wht[6])     # head
    c.p(20, 13, red[4])
    c.rect(19, 14, 22, 16, blu[4])     # chest armor
    c.p(19, 14, blu[5]); c.p(20, 15, yel[4]); c.p(21, 15, red[4])
    c.vline(18, 14, 16, wht[5])        # left arm + shield
    c.vline(23, 14, 16, wht[4])        # right arm + beam rifle (kur[2])
    c.p(24, 15, kur[2])
    c.vline(19, 17, 18, wht[6]); c.vline(22, 17, 18, wht[4])  # legs
    c.p(19, 18, red[4]); c.p(22, 18, red[3])

    # --- Shelf 2 Collectibles (y=21..27): Red Sports Car + Crystal + Figurine ---
    # Vintage red die-cast car (x=5..12, y=24..27)
    c.hline(5, 12, 27, kur[1])         # display plinth
    c.rect(6, 25, 11, 26, red[4])
    c.hline(7, 10, 24, red[5])
    c.p(8, 24, gls[6]); c.p(9, 24, gls[5])  # windshield
    c.p(7, 26, kur[0]); c.p(10, 26, kur[0]) # wheels
    c.p(5, 25, yel[5])                      # headlight

    # Teal crystal cluster (x=18..20, y=24..27)
    tea = R["teal"]
    c.vline(19, 23, 27, tea[5])
    c.vline(18, 25, 27, tea[4])
    c.vline(20, 24, 27, tea[3])
    c.p(19, 23, wht[6])

    # Pastel collector figurine (x=22..25, y=22..27)
    pnk = R["pink"]
    c.hline(22, 25, 27, kur[2])        # round stand
    c.rect(23, 22, 24, 23, pnk[4])     # hair/head
    c.p(23, 23, crm[5])                # face
    c.rect(23, 24, 24, 25, wht[5])     # dress
    c.hline(22, 25, 26, pnk[3])        # skirt flare

    # --- Shelf 3 Collectibles (y=30..37): Medal Plaque + Model Airship ---
    nav = R["navy"]
    c.box(6, 32, 11, 37, dw[3], nav[2])
    c.rect(8, 34, 9, 35, yel[5])       # gold medal inside velvet case
    c.p(8, 33, red[4]); c.p(9, 33, red[3])

    # Miniature wooden ship model (x=17..25, y=31..37)
    c.hline(19, 23, 37, yel[3])        # brass cradle
    c.hline(17, 25, 35, ced[4])        # hull top
    c.hline(18, 24, 36, wd[3])         # hull keel
    c.vline(20, 31, 34, wd[4])         # mast 1
    c.vline(23, 32, 34, wd[4])         # mast 2
    c.rect(19, 32, 20, 34, crm[5])     # sail 1
    c.rect(22, 32, 23, 34, crm[4])     # sail 2

    # --- Front Double Glass Doors Overlay (center mullion + reflections) ---
    c.vline(15, 10, 37, gls[3])
    c.vline(16, 10, 37, kur[2])
    # Subtle vertical glass edge glint along inner door frames
    c.vline(4, 12, 36, gls[3])
    # Tiny chrome door handles
    c.vline(14, 23, 25, R["steel"][5])
    c.vline(17, 23, 25, R["steel"][4])
    # Crisp diagonal glass sheen ticks placed in clear glass corners (never crossing models)
    for d in range(3):
        c.p(12 + d, 12 + d, gls[6])
        c.p(24 + d, 12 + d, gls[6])
        c.p(4 + d, 29 + d, gls[5])

    # --- Solid Dark-Walnut Lower Drawer Base (y=38..45) ---
    c.hline(3, 28, 38, ced[4])
    c.rect(4, 39, 27, 43, dw[4])
    c.hline(4, 27, 39, dw[5])
    c.hline(4, 27, 43, dw[2])
    # Sleek brass drawer pull
    c.hline(13, 18, 41, yel[4])
    c.p(13, 41, yel[5])
    c.hline(13, 18, 42, dw[1])

    # Short modern legs (y=44..46)
    c.rect(2, 44, 29, 44, kur[1])
    c.rect(4, 44, 27, 45, (0, 0, 0, 0))  # open clearance under cabinet
    c.rect(3, 44, 5, 46, kur[1])
    c.vline(3, 44, 45, kur[3])
    c.rect(26, 44, 28, 46, kur[1])
    c.hline(3, 5, 46, kur[0])
    c.hline(26, 28, 46, kur[0])
    # Re-lay shadow neatly under clearance
    c.rect(6, 45, 25, 46, sh)

    return c.save("mo2k-c01-display-vitrine")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-china-cabinet (2x3 = 32x48, Class A)
# Classic cream-painted upper glass hutch cabinet displaying blue-and-white porcelain plates and tea sets
# ---------------------------------------------------------------------------
def draw_china_cabinet() -> Path:
    c = Canvas(2, 3)  # 32x48
    crm = R["cream"]
    kin = R["kinari"]
    wd = R["wood"]
    blu = R["blue"]
    wht = R["white"]
    gls = R["glass"]
    yel = R["yellow"]
    sh = R["ink"][0]

    # Ground shadow
    c.rect(4, 46, 30, 47, sh)
    c.p(3, 46, sh)
    c.vline(30, 44, 46, sh)

    # Upper hutch body: x=3..28, y=2..27 (straight vertical sides)
    c.rect(3, 2, 28, 27, crm[0])

    # Deep 6px horizontal cream crown top (y=2..7) + bright molding (y=8) + frieze (y=9)
    c.hline(4, 27, 2, crm[2])
    c.rect(4, 3, 27, 7, crm[4])
    c.rect(4, 3, 19, 6, crm[5])
    c.hline(6, 16, 4, kin[4])
    c.hline(3, 28, 8, wht[6])     # crisp front cornice highlight
    c.p(3, 8, crm[2]); c.p(28, 8, crm[2])
    c.hline(4, 27, 9, crm[3])     # decorative dentil molding
    for xx in range(5, 27, 3):
        c.p(xx, 9, crm[5])

    # Upper hutch cream door frames (x=4, x=15..16, x=27)
    c.vline(4, 10, 27, crm[5])
    c.vline(27, 10, 27, crm[4])

    # Warm walnut interior back panel (x=5..26, y=10..26)
    c.rect(5, 10, 26, 26, wd[2])
    c.hline(5, 26, 10, wd[0])     # eave shadow

    # Hutch middle shelf at y=19
    c.hline(5, 26, 19, crm[5])
    c.hline(5, 26, 20, wd[0])

    # --- Upper Shelf (y=11..18): Blue-and-White Porcelain Display Plates (cleanly separated) ---
    def plate_lg(cx: int, cy: int) -> None:
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                c.p(cx + dx, cy + dy, wht[6])
        c.p(cx - 2, cy, blu[4]); c.p(cx + 2, cy, blu[3])
        c.p(cx, cy - 2, blu[4]); c.p(cx, cy + 2, blu[3])
        c.p(cx - 1, cy - 1, blu[5]); c.p(cx + 1, cy + 1, blu[3])
        c.p(cx, cy, blu[3])
        c.p(cx - 1, 18, wd[0]); c.p(cx + 1, 18, wd[0])

    def plate_sm(cx: int, cy: int) -> None:
        c.rect(cx - 1, cy - 1, cx + 1, cy + 1, wht[6])
        c.p(cx - 1, cy - 1, blu[4]); c.p(cx + 1, cy + 1, blu[3])
        c.p(cx, cy, blu[4])
        c.p(cx, 18, wd[0])

    plate_lg(8, 15)
    plate_sm(13, 16)
    plate_lg(20, 15)
    plate_sm(25, 16)

    # --- Second Shelf (y=21..26): Porcelain Teapot, Teacups & Ginger Jar ---
    # Porcelain teapot (x=6..11, y=22..26)
    c.hline(7, 10, 22, blu[4])     # lid
    c.p(8, 21, wht[6])             # lid knob
    c.rect(7, 23, 10, 26, wht[6])  # pot belly
    c.p(8, 24, blu[4]); c.p(9, 25, blu[3]); c.p(7, 25, blu[4])
    c.p(6, 24, wht[6]); c.p(6, 23, wht[5])  # spout
    c.p(11, 24, wht[5]); c.p(11, 25, wht[4])  # handle
    # Stacked teacup & saucer (x=12..14, y=24..26)
    c.hline(12, 14, 26, wht[5])
    c.rect(13, 24, 14, 25, wht[6])
    c.p(13, 25, blu[4])

    # Right bay: teacup set (x=18..20) + cobalt ginger jar (x=22..25, y=21..26)
    c.hline(18, 20, 26, wht[5])
    c.rect(18, 24, 19, 25, wht[6])
    c.p(19, 25, blu[3])

    c.hline(23, 24, 21, blu[4])    # ginger jar lid
    c.rect(22, 22, 25, 26, wht[6])
    c.p(22, 23, blu[4]); c.p(24, 23, blu[3])
    c.p(23, 24, blu[3]); c.p(25, 25, blu[2])
    c.p(22, 25, blu[4])

    # Center double-door cream stile & glass mullions + subtle glass reflection
    c.vline(15, 10, 27, crm[5])
    c.vline(16, 10, 27, crm[3])
    c.p(14, 22, yel[4]); c.p(17, 22, yel[3])  # upper brass knobs
    for d in range(3):
        c.p(6 + d, 12 + d, gls[6])
        c.p(18 + d, 21 + d, gls[6])

    # --- Stepped-Out Lower Credenza Waist (x=2..29, y=27..45) ---
    c.rect(2, 27, 29, 45, crm[0])
    # 3/4 counter waist ledge (y=27..28) + front lip (y=29) + shadow (y=30)
    c.hline(3, 28, 27, crm[5])
    c.hline(3, 28, 28, wht[6])
    c.hline(3, 28, 29, crm[3])
    c.rect(3, 30, 28, 44, crm[4])
    c.vline(3, 30, 44, crm[5])
    c.vline(28, 30, 44, crm[3])

    # Twin upper cutlery drawers (y=31..34)
    for dx0, dx1 in ((5, 14), (17, 26)):
        c.box(dx0, 31, dx1, 34, crm[2], crm[5])
        c.hline(dx0 + 1, dx1 - 1, 31, crm[6])
        mx = (dx0 + dx1) // 2
        c.p(mx, 32, yel[5]); c.p(mx + 1, 32, yel[3])

    # Twin lower raised-panel doors (y=36..43)
    for dx0, dx1, kx in ((5, 14, 13), (17, 26, 18)):
        c.box(dx0, 36, dx1, 43, crm[2], crm[4])
        c.box(dx0 + 1, 37, dx1 - 1, 42, crm[5], crm[5])
        c.hline(dx0 + 1, dx1 - 1, 42, crm[3])
        c.p(kx, 39, yel[4]); c.p(kx, 40, crm[1])

    # Classic bracket skirt base (y=44..46)
    c.hline(3, 28, 44, crm[3])
    c.rect(7, 45, 24, 45, (0, 0, 0, 0))  # arch cutout under apron
    c.rect(3, 44, 6, 46, crm[3])
    c.vline(3, 44, 45, crm[5])
    c.hline(3, 6, 46, crm[0])
    c.rect(25, 44, 28, 46, crm[2])
    c.hline(25, 28, 46, crm[0])
    c.rect(7, 45, 24, 46, sh)

    return c.save("mo2k-c01-china-cabinet")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-modular-cube-3x3 (3x3 = 48x48, Class A)
# Modern white 3x3 cube shelving unit mixing woven rattan baskets, vinyl records, and decor pieces
# ---------------------------------------------------------------------------
def draw_modular_cube_3x3() -> Path:
    c = Canvas(3, 3)  # 48x48
    wht = R["white"]
    cw = R["coolwhite"]
    pav = R["pavement"]
    strw = R["straw"]
    ced = R["cedar"]
    wd = R["wood"]
    sh = R["ink"][0]

    # Ground shadow
    c.rect(4, 46, 46, 47, sh)
    c.p(3, 46, sh)
    c.vline(46, 44, 46, sh)

    # Straight vertical outer silhouette: x=2..45, y=3..45
    c.rect(2, 3, 45, 45, cw[0])

    # Deep 6px horizontal matte-white top plane (y=3..9) + bright 1px front bevel (y=10) + frame fascia (y=11)
    c.hline(3, 44, 3, cw[2])
    c.rect(3, 4, 44, 9, cw[4])
    c.rect(3, 4, 28, 8, wht[4])
    c.hline(6, 22, 5, wht[5])
    c.hline(3, 44, 10, wht[6])
    c.p(44, 10, wht[5])
    c.hline(3, 44, 11, cw[2])

    # Front white frame face (x=3..44, y=12..44)
    c.rect(3, 12, 44, 44, wht[5])
    c.vline(3, 4, 44, wht[5])
    c.p(3, 10, wht[6])
    c.vline(44, 4, 44, cw[3])
    c.hline(3, 44, 44, cw[3])

    # 3x3 Cubby Coordinates
    # Cols: (5..15), (18..29), (32..42); Dividers at x=16..17, x=30..31
    # Rows: (12..20), (23..31), (34..42); Shelves at y=21..22, y=32..33
    cols = [(5, 15), (18, 29), (32, 42)]
    rows = [(12, 20), (23, 31), (34, 42)]

    for sy in (21, 32):
        c.hline(3, 44, sy, wht[6])
        c.hline(3, 44, sy + 1, cw[3])

    for cx0, cx1 in cols:
        for cy0, cy1 in rows:
            # Dark recessed cubby back + visible 2px 3/4 inner cubby floor + 1px left inner wall
            c.rect(cx0, cy0, cx1, cy1, pav[1])
            c.hline(cx0, cx1, cy0, pav[0])         # inner eave shadow
            c.vline(cx0, cy0 + 1, cy1, cw[2])      # inner left wall depth
            c.hline(cx0, cx1, cy1 - 1, cw[3])      # 3/4 cubby floor back
            c.hline(cx0, cx1, cy1, cw[4])          # 3/4 cubby floor front

    # Helper: woven rattan storage basket filling a cubby
    def rattan_basket(cx0: int, cx1: int, cy0: int, cy1: int) -> None:
        bx0, bx1 = cx0 + 1, cx1 - 1
        by0, by1 = cy0 + 1, cy1
        c.rect(bx0, by0, bx1, by1, strw[2])
        for yy in range(by0 + 1, by1 + 1):
            for xx in range(bx0, bx1 + 1):
                if (xx + yy) % 2 == 0:
                    c.p(xx, yy, strw[3])
                elif (xx * 3 + yy) % 5 == 0:
                    c.p(xx, yy, ced[4])
        # 1px 3/4 top rim of basket + dark oval handle slot
        c.hline(bx0, bx1, by0, strw[4])
        c.vline(bx0, by0, by1, strw[3])
        c.vline(bx1, by0 + 1, by1, strw[1])
        mx = (bx0 + bx1) // 2
        c.hline(mx - 1, mx + 1, by0 + 2, wd[0])
        c.hline(mx - 1, mx + 1, by0 + 3, strw[4])

    # Helper: vinyl record sleeves filling a cubby
    def vinyl_cubby(cx0: int, cx1: int, cy0: int, cy1: int, palette_cycle: list) -> None:
        for i, xx in enumerate(range(cx0 + 1, cx1)):
            rmp = palette_cycle[i % len(palette_cycle)]
            top_y = cy0 + 1 + (i % 2)
            c.p(xx, top_y, R["cream"][5])
            for yy in range(top_y + 1, cy1 + 1):
                c.p(xx, yy, rmp[4 if yy < cy0 + 5 else 3])

    red, yel, blu, tea, nav, org, mapl, grn, crm, brk = (
        R["red"], R["yellow"], R["blue"], R["teal"], R["navy"],
        R["orange"], R["maple"], R["green"], R["cream"], R["brick"]
    )

    # Populate 9 cubes:
    # (0, 0): Vinyl records
    vinyl_cubby(*cols[0], *rows[0], [red, crm, tea, yel, nav, blu, org, crm, mapl])

    # (0, 1): Sculptural terracotta vase & white arch object
    c.rect(21, 15, 24, 20, brk[4])
    c.vline(21, 15, 19, brk[5])
    c.vline(24, 16, 20, brk[2])
    c.hline(22, 23, 14, brk[5])
    c.p(22, 12, R["foliage"][4]); c.p(23, 13, R["foliage"][5])
    c.rect(26, 17, 28, 20, crm[5])
    c.p(27, 19, pav[1])

    # (0, 2): Woven rattan basket
    rattan_basket(*cols[2], *rows[0])

    # (1, 0): Woven rattan basket
    rattan_basket(*cols[0], *rows[1])

    # (1, 1): Retro walnut-and-black Bluetooth speaker + clock display
    kur = R["kuro"]
    c.rect(20, 26, 27, 30, ced[4])
    c.rect(21, 27, 26, 29, kur[2])
    c.p(22, 28, tea[5]); c.p(23, 28, tea[4])  # LED clock digits
    c.p(25, 28, yel[4])                        # brass tuning knob

    # (1, 2): Upright hardcover books + white bookend
    b_specs = [(33, 2, nav), (35, 2, org), (37, 2, tea), (39, 2, crm)]
    for bx, bw, brmp in b_specs:
        c.hline(bx, bx + bw - 1, 25, crm[5])
        c.vline(bx, 26, 31, brmp[4])
        c.vline(bx + 1, 26, 31, brmp[2])
    c.vline(41, 28, 31, wht[6])

    # (2, 0): Flush white cabinet door insert
    c.rect(5, 34, 15, 42, cw[4])
    c.hline(5, 15, 34, wht[6])
    c.vline(5, 34, 42, wht[5])
    c.vline(15, 34, 42, cw[2])
    c.p(13, 38, R["steel"][4])

    # (2, 1): Dense vinyl LP collection
    vinyl_cubby(*cols[1], *rows[2], [blu, yel, crm, red, nav, tea, crm, org, grn, mapl])

    # (2, 2): Woven rattan basket
    rattan_basket(*cols[2], *rows[2])

    # Minimalist top-plane accents (leaving wide white 6px top plane super clean)
    # Small sage ceramic succulent on top-left (x=7..11, y=1..6)
    mid = R["midori"]
    fol = R["foliage"]
    c.hline(7, 12, 7, cw[3])  # contact shadow on white top
    c.rect(8, 4, 11, 6, mid[4])
    c.vline(8, 4, 6, mid[5]); c.vline(11, 4, 6, mid[2])
    c.hline(8, 11, 2, fol[5])
    c.p(9, 1, fol[6]); c.p(10, 1, fol[4]); c.p(7, 3, fol[4]); c.p(12, 3, fol[3])

    # Flat art book stack on top-right (x=33..40, y=5..8)
    c.hline(34, 41, 8, cw[3])
    c.rect(33, 6, 40, 7, tea[4])
    c.hline(33, 40, 5, tea[5])
    c.hline(34, 40, 7, wht[6])  # book page edge

    return c.save("mo2k-c01-modular-cube-3x3")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-fireplace-modern (3x2 = 48x32, Class A)
# Sleek white-marble-and-slate modern fireplace mantel with glowing orange ember hearth and framed art above
# ---------------------------------------------------------------------------
def draw_fireplace_modern() -> Path:
    c = Canvas(3, 2)  # 48x32
    wht = R["white"]
    cw = R["coolwhite"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    ced = R["cedar"]
    wd = R["wood"]
    sh = R["ink"][0]

    # Ground shadow
    c.rect(3, 31, 46, 31, sh)
    c.vline(46, 29, 31, sh)

    # Full-width white Carrara marble mantel top slab: x=2..45
    # 6px horizontal top plane (y=6..11) + 1px front bevel (y=12) + 1px slab face (y=13) + 1px eave shadow (y=14)
    c.box(2, 6, 45, 13, cw[0], wht[5])
    c.hline(3, 44, 6, cw[2])
    c.rect(3, 7, 32, 10, wht[6])
    # Subtle Carrara marble diagonal grey veins across top plane
    for vx, vy in [(6, 8), (7, 9), (8, 9), (12, 7), (13, 8), (35, 8), (36, 9), (37, 10), (41, 7), (42, 8)]:
        c.p(vx, vy, cw[3])
    c.hline(3, 44, 12, wht[6])
    c.hline(3, 44, 13, cw[3])

    # Lower mantel body (x=3..44, y=14..27) — straight vertical sides
    c.rect(3, 14, 44, 27, cw[0])
    # Left & right white marble pilasters (x=4..9 and x=38..43)
    c.rect(4, 15, 9, 27, wht[5])
    c.vline(4, 15, 27, wht[6])
    c.rect(38, 15, 43, 27, wht[4])
    c.vline(43, 15, 27, cw[3])
    # Subtle marble veins on pilasters
    for vx, vy in [(5, 18), (6, 19), (7, 20), (6, 24), (7, 25), (39, 17), (40, 18), (41, 23), (42, 24)]:
        c.p(vx, vy, cw[3])

    # Dark charcoal slate inner surround (x=10..37, y=15..27)
    c.rect(10, 15, 37, 27, kur[3])
    c.hline(4, 43, 14, kur[0])  # strong 1px eave overhang shadow under mantel slab
    c.hline(10, 37, 15, kur[1])
    # Slate ashlar tile joints
    c.hline(10, 37, 17, kur[2])
    for jx in (16, 24, 31):
        c.vline(jx, 15, 17, kur[1])
    c.hline(10, 12, 22, kur[1])
    c.hline(35, 37, 22, kur[1])

    # Wide linear glass ember hearth firebox (x=13..34, y=18..26)
    c.box(12, 18, 35, 27, kur[1], kur[0])
    c.rect(13, 19, 34, 26, R["ink"][0])

    # Glowing crushed ember bed (y=24..26)
    for xx in range(14, 34):
        c.p(xx, 26, red[2 if xx % 2 == 0 else 3])
        c.p(xx, 25, red[4] if (xx * 3) % 4 else org[4])
        if xx % 3 == 0:
            c.p(xx, 25, yel[4])
        c.p(xx, 24, red[3] if xx % 2 else org[3])

    # Lively modern dancing flames (x=15..32, y=19..24)
    flame_cols = [
        (16, 23, org[3]), (17, 22, org[4]), (17, 23, yel[4]),
        (18, 21, org[4]), (18, 22, yel[4]), (18, 23, yel[5]),
        (19, 23, org[4]),
        (21, 20, org[3]), (21, 21, org[5]), (21, 22, yel[5]), (21, 23, crm[6]),
        (22, 19, org[4]), (22, 20, yel[4]), (22, 21, yel[5]), (22, 22, crm[6]), (22, 23, yel[5]),
        (23, 21, org[4]), (23, 22, yel[4]), (23, 23, yel[5]),
        (25, 21, org[3]), (25, 22, org[5]), (25, 23, yel[4]),
        (26, 20, org[4]), (26, 21, yel[4]), (26, 22, yel[5]), (26, 23, crm[6]),
        (27, 22, org[4]), (27, 23, yel[4]),
        (29, 21, org[3]), (29, 22, org[5]), (29, 23, yel[5]),
        (30, 22, org[4]), (30, 23, org[5]),
        (31, 23, org[3]),
    ]
    for fx, fy, fc in flame_cols:
        c.p(fx, fy, fc)

    # Subtle tempered glass corner ticks
    c.p(14, 19, ibu[5]); c.p(15, 20, ibu[4])
    c.p(33, 19, ibu[4])

    # Stepped-out slate hearth base plinth (x=2..45, y=28..30)
    c.box(2, 28, 45, 30, kur[0], kur[2])
    c.hline(3, 44, 28, kur[4])
    # Warm firelight bounce on the 3/4 slate hearth ledge directly in front of firebox!
    c.hline(15, 32, 28, R["brick"][4])
    c.hline(19, 28, 28, org[3])

    # Framed modern abstract art resting/mounted at back center above mantel (x=16..31, y=0..8)
    # Note: sits at y=8 so y=9..11 (3px) of marble mantel shelf remains visible right in front of it,
    # and left/right wings (x=3..15 and x=32..44) expose the full 6px marble top!
    c.hline(16, 32, 9, cw[2])  # contact shadow on marble top
    c.box(16, 0, 31, 8, wd[1], crm[5])
    c.box(17, 1, 30, 7, ced[4], crm[5])
    c.hline(17, 30, 1, ced[5])
    # Abstract geometric artwork inside mat (x=19..28, y=2..6)
    c.rect(19, 2, 28, 6, crm[4])
    c.rect(19, 3, 23, 6, R["brick"][4])
    c.rect(20, 2, 22, 4, org[4])
    c.rect(24, 2, 28, 5, R["navy"][3])
    c.rect(25, 4, 27, 6, yel[4])

    # Two tiny brass taper candlesticks on left marble wing (x=6, x=9)
    c.hline(6, 10, 9, cw[3])
    c.vline(6, 5, 8, yel[4]); c.p(6, 4, wht[6]); c.p(6, 3, yel[5])
    c.vline(9, 6, 8, yel[3]); c.p(9, 5, wht[6]); c.p(9, 4, org[4])

    return c.save("mo2k-c01-fireplace-modern")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-wall-shelf-unit (2x3 = 32x48, Class C)
# Open matte-black steel ladder shelf with 4 oak planks holding plants, speakers, and ceramics
# ---------------------------------------------------------------------------
def draw_wall_shelf_unit() -> Path:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    wd = R["wood"]
    sh = R["ink"][0]

    # Ground contact shadows for 4 open legs (rear legs higher at y=43, front legs lower at y=46)
    c.rect(6, 43, 9, 44, sh)
    c.rect(25, 43, 28, 44, sh)
    c.rect(3, 46, 7, 47, sh)
    c.rect(27, 46, 30, 47, sh)

    # Rear matte-black steel vertical posts (x=6..7 left-back, x=24..25 right-back, y=2..43)
    c.vline(6, 2, 43, kur[1])
    c.vline(7, 2, 43, kur[2])
    c.vline(24, 2, 43, kur[1])
    c.vline(25, 2, 43, kur[2])
    # Top rear crossbar (thin stabilizer bar)
    c.hline(7, 24, 3, kur[1])
    # Subtle open X-wire tension rod in middle back (classic industrial open shelf detail!)
    for i in range(16):
        xx1 = 8 + i
        yy1 = 14 + i
        xx2 = 23 - i
        c.p(xx1, yy1, stl[2])
        c.p(xx2, yy1, stl[1])

    # Side 3/4 depth struts connecting front posts (x=3..4, 27..28) to rear posts (x=6..7, 24..25)
    plank_ys = [9, 20, 31, 40]
    c.hline(4, 6, 4, kur[2])
    c.hline(25, 27, 4, kur[2])

    # 4 Warm Oak Shelf Planks (each has 3px horizontal 3/4 top + 1px bright lip + 1px under-edge)
    for py in plank_ys:
        # Side steel support bars
        c.hline(4, 6, py + 2, kur[2])
        c.hline(25, 27, py + 2, kur[1])
        # 3px horizontal plank top (py..py+2)
        c.hline(5, 26, py, wd[2])
        c.rect(4, py + 1, 27, py + 2, ced[4])
        c.hline(5, 19, py + 1, ced[5])
        # 1px bright front bevel (py+3) + 1px plank thickness (py+4)
        c.hline(4, 27, py + 3, ced[6])
        c.hline(4, 27, py + 4, wd[2])

    # Front matte-black steel vertical posts (x=3..4 left-front, x=27..28 right-front, y=4..46)
    c.vline(3, 4, 46, kur[0])
    c.vline(4, 4, 46, stl[2])
    c.vline(27, 4, 46, stl[1])
    c.vline(28, 4, 46, kur[0])
    # Post top caps
    c.hline(3, 4, 4, stl[3]); c.hline(27, 28, 4, stl[2])
    c.hline(6, 7, 2, kur[3]); c.hline(24, 25, 2, kur[3])

    # --- Props on Plank 1 (y=9..13) ---
    # Potted pothos plant (x=7..12) with trailing vine spilling left/front
    brk = R["brick"]
    fol = R["foliage"]
    c.rect(8, 7, 11, 10, brk[4])
    c.vline(8, 7, 10, brk[5]); c.vline(11, 7, 10, brk[2])
    for fx, fy, fc in [
        (8, 5, fol[5]), (9, 4, fol[6]), (10, 5, fol[4]), (11, 5, fol[5]),
        (7, 6, fol[5]), (9, 6, fol[4]), (12, 6, fol[3]),
        (7, 8, fol[4]), (6, 9, fol[5]), (7, 10, fol[3]),
        (6, 11, fol[5]), (7, 12, fol[2]), (6, 13, fol[4]), (5, 14, fol[5]), (6, 15, fol[3]),
    ]:
        c.p(fx, fy, fc)

    # Ceramic diffuser & small framed mini print (x=17..23)
    crm = R["cream"]
    c.rect(18, 7, 20, 10, crm[5])
    c.p(18, 7, crm[6]); c.p(20, 10, crm[3])
    c.p(18, 5, ced[4]); c.p(20, 5, ced[5]); c.p(19, 6, ced[3])  # reed sticks
    c.rect(22, 8, 24, 10, R["teal"][4])
    c.p(22, 8, R["teal"][5])

    # --- Props on Plank 2 (y=20..24): Bookshelf Speakers & Mini Book Stack ---
    org = R["orange"]
    for sx in (6, 20):
        c.box(sx, 15, sx + 4, 21, kur[0], kur[2])
        c.vline(sx + 1, 16, 20, kur[3])
        c.p(sx + 2, 17, org[3])             # tweeter
        c.rect(sx + 2, 19, sx + 3, 20, org[4])  # copper woofer cone
        c.p(sx + 2, 19, R["yellow"][4])
    # Horizontal mini books between speakers (x=12..18, y=18..21)
    c.hline(12, 18, 21, R["navy"][3]); c.p(18, 21, crm[5])
    c.hline(12, 17, 20, R["red"][4]); c.p(17, 20, crm[5])
    c.hline(13, 17, 19, crm[5])

    # --- Props on Plank 3 (y=31..35): Handcrafted Ceramics ---
    blu = R["blue"]
    # Tall cobalt pitcher (x=7..10, y=26..32)
    c.rect(7, 27, 9, 32, blu[4])
    c.vline(7, 27, 31, blu[5]); c.vline(9, 28, 32, blu[2])
    c.hline(7, 9, 26, blu[5])
    c.p(10, 28, blu[3]); c.p(10, 30, blu[3]); c.p(10, 29, blu[2])  # handle
    # Cream stoneware bowl (x=12..17, y=29..32)
    c.hline(12, 17, 29, crm[6])
    c.rect(12, 30, 17, 31, crm[5])
    c.hline(13, 16, 32, crm[3])
    # Terracotta ribbed jar (x=20..23, y=28..32)
    c.rect(20, 28, 23, 32, brk[4])
    c.vline(20, 28, 31, brk[5]); c.vline(23, 29, 32, brk[2])
    c.hline(21, 22, 27, crm[5])

    # --- Props on Plank 4 (y=40..44): Woven Seagrass Box & Art Magazines ---
    strw = R["straw"]
    c.rect(7, 37, 15, 41, strw[2])
    for xx in range(7, 16):
        for yy in range(38, 42):
            if (xx + yy) % 2 == 0:
                c.p(xx, yy, strw[3])
    c.hline(7, 15, 37, strw[4])
    c.hline(10, 12, 39, wd[1])
    # Stacked large magazines (x=17..24, y=39..41)
    c.rect(17, 40, 24, 41, R["teal"][3])
    c.hline(17, 23, 39, crm[5])
    c.hline(18, 22, 39, org[4])

    return c.save("mo2k-c01-wall-shelf-unit")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-chest-living (3x2 = 48x32, Class A)
# Warm teak 6-drawer living room chest with brass pulls, deep tabletop holding lamp and ceramic bust
# ---------------------------------------------------------------------------
def draw_chest_living() -> Path:
    c = Canvas(3, 2)  # 48x32
    fw = R["floorwood"]
    ced = R["cedar"]
    wd = R["wood"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    sh = R["ink"][0]

    # Ground shadow under mid-century legs
    c.rect(4, 30, 45, 31, sh)
    c.rect(6, 29, 43, 30, sh)

    # Straight vertical teak credenza body: x=2..45, y=5..27
    c.rect(2, 5, 45, 27, wd[0])

    # Deep 6px horizontal warm-teak tabletop (y=5..10) + bright front bevel (y=11) + case rim (y=12)
    c.hline(3, 44, 5, fw[1])
    c.rect(3, 6, 44, 10, fw[4])
    c.rect(3, 6, 29, 8, fw[5])
    c.hline(7, 19, 7, ced[5])
    c.hline(22, 35, 9, fw[3])
    c.hline(3, 44, 11, ced[6])   # crisp 1px front bevel highlight
    c.p(44, 11, ced[5])
    c.hline(3, 44, 12, fw[2])

    # Outer case stiles & bottom rail
    c.vline(3, 6, 26, fw[4])
    c.vline(44, 6, 26, fw[2])
    c.hline(3, 44, 13, wd[0])    # 1px eave shadow above top drawers
    c.hline(3, 44, 26, fw[2])

    # 6 Drawers: 3 columns x 2 rows
    d_cols = [(4, 16), (18, 29), (31, 43)]
    d_rows = [(14, 19), (21, 25)]

    # Dividers between drawers
    c.hline(4, 43, 20, wd[1])
    c.vline(17, 14, 25, wd[1])
    c.vline(30, 14, 25, wd[1])

    for dx0, dx1 in d_cols:
        for dy0, dy1 in d_rows:
            c.rect(dx0, dy0, dx1, dy1, fw[3])
            c.hline(dx0, dx1, dy0, fw[5])      # top drawer bevel
            c.vline(dx0, dy0, dy1, fw[4])      # left drawer bevel
            c.hline(dx0, dx1, dy1, fw[2])      # bottom shade
            # Subtle wood grain streak
            c.hline(dx0 + 2, dx1 - 3, dy0 + 1, fw[4])
            # Gleaming 3px brass bar pull + 1px drop shadow
            mx = (dx0 + dx1) // 2
            py = (dy0 + dy1) // 2
            c.hline(mx - 1, mx + 1, py, yel[4])
            c.p(mx - 1, py, yel[5])
            c.hline(mx - 1, mx + 1, py + 1, wd[1])

    # Mid-century tapered teak legs with brass ferrules (y=28..30)
    # Rear legs (slightly darker, ending y=29)
    c.rect(8, 28, 9, 29, wd[1])
    c.rect(38, 28, 39, 29, wd[1])
    # Front legs (ending y=30 with brass tips)
    c.rect(4, 28, 5, 30, fw[3]); c.p(4, 30, yel[4]); c.p(5, 30, yel[3])
    c.vline(3, 28, 30, wd[0]); c.vline(6, 28, 30, wd[0])
    c.rect(42, 28, 43, 30, fw[2]); c.p(42, 30, yel[4]); c.p(43, 30, yel[3])
    c.vline(41, 28, 30, wd[0]); c.vline(44, 28, 30, wd[0])

    # --- Tabletop Props (sitting cleanly on the 6px teak top) ---
    # 1. Mid-century pleated table lamp on left (x=6..13, y=0..8)
    c.hline(8, 12, 9, fw[2])      # contact shadow on teak top
    c.hline(8, 11, 8, yel[4])     # brass base
    c.p(8, 8, yel[5])
    c.vline(9, 5, 7, yel[4]); c.vline(10, 5, 7, yel[3])  # brass stem
    # Warm bulb glow under shade
    c.hline(7, 12, 5, yel[5])
    # Cream linen drum shade (x=6..13, y=0..4)
    c.box(6, 0, 13, 4, crm[1], crm[5])
    c.rect(7, 1, 10, 3, crm[6])
    c.vline(12, 1, 3, crm[4])

    # 2. Small shallow brass catch-all dish at center (x=21..26, y=7..8)
    c.hline(21, 26, 9, fw[2])
    c.hline(21, 26, 8, yel[3])
    c.hline(22, 25, 7, yel[5])

    # 3. Minimalist matte-white classical ceramic bust sculpture on right (x=34..40, y=1..8)
    cw = R["coolwhite"]
    c.hline(35, 41, 9, fw[2])             # contact shadow
    c.hline(36, 38, 8, R["darkwood"][3])  # dark plinth base
    c.hline(35, 39, 7, wht[4])            # classical bust lower chest
    c.hline(35, 39, 6, wht[5])            # sloped shoulders
    c.p(35, 6, wht[6]); c.p(39, 6, cw[3]); c.p(39, 7, cw[3])
    c.hline(36, 38, 5, wht[5])            # upper shoulders/collarbone
    c.p(37, 4, cw[4])                     # sculpted neck/chin shadow
    c.rect(36, 2, 38, 3, wht[6])          # classical head
    c.p(38, 2, cw[4]); c.p(38, 3, cw[3])
    c.hline(36, 37, 1, wht[6])            # rounded crown

    return c.save("mo2k-c01-chest-living")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-shoe-cabinet-ent (3x2 = 48x32, Class A)
# Entryway slatted-wood shoe storage cabinet with cushioned bench top and umbrella stand beside it
# ---------------------------------------------------------------------------
def draw_shoe_cabinet_ent() -> Path:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    wd = R["wood"]
    kin = R["kinari"]
    stn = R["stone"]
    kur = R["kuro"]
    wht = R["white"]
    nav = R["navy"]
    tea = R["teal"]
    yel = R["yellow"]
    sh = R["ink"][0]

    # Ground shadow for cabinet + side umbrella stand
    c.rect(3, 30, 37, 31, sh)
    c.rect(39, 30, 46, 31, sh)

    # --- Main Slatted-Wood Shoe Storage Bench (x=2..36, y=7..30) ---
    c.rect(2, 7, 36, 29, wd[0])

    # Deep 6px horizontal top deck (y=7..12) + front bevel (y=13) + fascia (y=14)
    c.hline(3, 35, 7, wd[2])
    c.rect(3, 8, 35, 12, ced[4])
    c.rect(27, 8, 34, 11, ced[5])
    c.hline(3, 35, 13, ced[6])
    c.hline(3, 35, 14, ced[3])

    # Plump cushioned bench pad resting naturally on left/center of top (x=3..26, y=6..12)
    c.hline(4, 25, 6, stn[2])             # soft back cushion seam
    c.rect(3, 7, 26, 10, kin[4])          # 4px horizontal 3/4 cushion top
    c.rect(4, 7, 22, 9, kin[5])
    c.hline(4, 25, 10, R["cream"][6])     # plump front piped cushion highlight
    c.hline(3, 26, 11, kin[3])            # cushion front thickness
    c.hline(3, 26, 12, stn[2])            # cushion contact seam onto oak deck
    c.vline(3, 7, 11, stn[2])
    c.vline(26, 7, 11, stn[2])
    # Button tuft dimples on 3/4 cushion top
    for tx in (8, 15, 21):
        c.p(tx, 8, stn[3])
        c.p(tx, 9, R["cream"][6])

    # Small ceramic key bowl on exposed right oak ledge (x=29..33, y=8..10)
    c.hline(29, 34, 11, ced[3])
    c.hline(29, 33, 10, wht[4])
    c.hline(29, 33, 9, wht[6])
    c.p(31, 9, yel[4])  # brass key glint

    # Front cabinet frame & slatted louver doors (y=15..27)
    c.rect(3, 15, 35, 27, ced[4])
    c.hline(3, 35, 15, wd[0])   # eave shadow under bench lip
    c.vline(3, 15, 28, ced[5])
    c.vline(35, 15, 28, ced[3])
    c.vline(19, 16, 27, wd[1])  # center door split

    # Two slatted louver doors: (x=5..17) and (x=21..33)
    for lx0, lx1 in ((5, 17), (21, 33)):
        c.box(lx0, 16, lx1, 26, wd[2], ced[4])
        for sy in range(17, 26, 2):
            c.hline(lx0 + 1, lx1 - 1, sy, ced[5])
            if sy + 1 <= 25:
                c.hline(lx0 + 1, lx1 - 1, sy + 1, wd[1])

    # Sleek matte-black door pulls
    c.vline(17, 19, 22, kur[1])
    c.vline(21, 19, 22, kur[1])

    # Open lower shoe shelf clearance at bottom (y=28..30) with sneakers tucked underneath!
    c.hline(3, 35, 27, ced[3])
    c.rect(5, 28, 33, 30, sh)
    # Cabinet corner legs
    c.rect(2, 28, 5, 30, wd[0]); c.rect(3, 28, 4, 29, ced[4])
    c.rect(33, 28, 36, 30, wd[0]); c.rect(34, 28, 35, 29, ced[3])
    # Pair of neat white/navy sneakers peeking in bottom cubby (x=9..17, y=28..30)
    c.rect(9, 29, 12, 30, wht[5]); c.hline(10, 12, 28, nav[4])
    c.rect(14, 29, 17, 30, wht[5]); c.hline(15, 17, 28, nav[3])
    # Pair of tan loafers on right (x=23..29)
    c.rect(23, 29, 25, 30, ced[4])
    c.rect(27, 29, 29, 30, ced[3])

    # --- Compact Cylindrical Umbrella Stand Beside Cabinet (x=38..45, y=10..30) ---
    # Umbrellas protruding first (y=10..17)
    # 1. Curved oak J-handle teal umbrella (x=39..42, y=10..17)
    c.hline(39, 41, 10, ced[5])
    c.p(39, 11, ced[5]); c.vline(41, 11, 13, ced[4])
    c.rect(40, 13, 42, 17, tea[4])
    c.vline(40, 13, 17, tea[5])
    # 2. Mustard folded umbrella (x=42..44, y=12..17)
    c.hline(43, 44, 12, kur[2])
    c.rect(42, 13, 44, 17, yel[4])
    c.vline(44, 13, 17, yel[2])

    # Elliptical 3/4 top mouth of charcoal stand (x=38..45, y=15..18, 4px ellipse)
    stl = R["steel"]
    c.hline(39, 44, 15, stl[4])
    c.rect(38, 16, 45, 29, kur[0])
    c.rect(39, 16, 44, 17, sh)       # hollow dark opening around umbrella shafts
    c.p(38, 16, kur[3]); c.p(45, 16, kur[2])
    c.p(40, 16, tea[4]); c.p(41, 16, tea[3]); c.p(43, 16, yel[3])
    c.p(40, 17, tea[4]); c.p(41, 17, tea[3]); c.p(43, 17, yel[3])
    c.hline(39, 44, 18, stl[4])      # crisp front lip of ellipse
    c.p(43, 18, kur[4]); c.p(44, 18, kur[3])

    # Cylindrical charcoal stand body (x=38..45, y=19..29)
    for yy in range(19, 29):
        c.p(39, yy, kur[3])
        c.p(40, yy, kur[4])          # cylinder highlight
        c.p(41, yy, kur[3])
        c.p(42, yy, kur[2])
        c.p(43, yy, kur[1])
        c.p(44, yy, kur[2])
    # Curved bottom rim
    c.hline(39, 44, 29, kur[2])
    c.p(38, 29, (0, 0, 0, 0)); c.p(45, 29, (0, 0, 0, 0))
    c.hline(39, 44, 30, kur[0])

    return c.save("mo2k-c01-shoe-cabinet-ent")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-umbrella-stand (1x2 = 16x32, Class C)
# Fluted navy-ceramic entryway umbrella stand holding a clear vinyl umbrella and a red folded umbrella
# ---------------------------------------------------------------------------
def draw_umbrella_stand() -> Path:
    c = Canvas(1, 2)  # 16x32
    nav = R["navy"]
    gls = R["glass"]
    cw = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    crm = R["cream"]
    ced = R["cedar"]
    sh = R["ink"][0]

    # Elliptical ground shadow (x=4..14, y=29..30)
    c.hline(5, 13, 29, sh)
    c.hline(4, 14, 30, sh)
    c.hline(6, 12, 31, sh)

    # --- Elliptical 3/4 Ceramic Top Mouth (x=3..12, y=13..17, 5px tall ellipse!) ---
    # Back arc of ceramic rim
    c.hline(5, 10, 13, nav[4])
    c.p(4, 14, nav[5]); c.p(11, 14, nav[3])
    c.p(3, 15, nav[4]); c.p(12, 15, nav[2])
    # Dark interior hollow inside ellipse
    c.rect(5, 14, 10, 16, sh)
    c.p(4, 15, sh); c.p(11, 15, sh)

    # --- Protruding Umbrellas (drawn inside hollow BEFORE front ceramic lip!) ---
    # 1. Tall clear vinyl stick umbrella on left (x=4..7, y=2..16, leaving x=4/10..11 hollow visible)
    # White J-hook handle (y=2..6)
    c.hline(4, 6, 2, wht[6])
    c.p(3, 3, wht[6]); c.p(3, 4, cw[4])
    c.vline(6, 3, 6, wht[5])
    # Steel center shaft + translucent clear vinyl furled canopy (x=5..7, y=7..16)
    c.vline(6, 7, 16, R["steel"][4])
    for yy in range(7, 17):
        c.p(5, yy, cw[5] if yy % 2 == 0 else gls[6])
        c.p(7, yy, gls[5] if yy < 13 else gls[4])
    c.p(6, 11, wht[6])  # clear snap strap

    # 2. Compact bright red folded umbrella on right (x=8..10, y=7..16)
    c.hline(9, 10, 7, ced[5])     # wooden button handle
    c.p(11, 8, R["kuro"][2])      # wrist loop
    for yy in range(8, 17):
        c.p(8, yy, red[4])
        c.p(9, yy, red[5])
        c.p(10, yy, red[2])
    c.hline(8, 10, 12, red[1])    # velcro strap band

    # --- Front Lip of Elliptical Ceramic Rim & Fluted Cylinder Body (x=3..12, y=16..29) ---
    c.p(3, 16, nav[0]); c.p(4, 16, nav[5]); c.p(11, 16, nav[3]); c.p(12, 16, nav[0])
    c.hline(5, 10, 17, nav[5])
    c.p(9, 17, nav[4]); c.p(10, 17, nav[3])

    # Fluted vertical ribs (y=17..28)
    for yy in range(17, 29):
        c.p(3, yy, nav[0])        # left dark navy outline
        c.p(4, yy, nav[4])        # rib 1 (lit)
        if yy >= 18:
            c.p(5, yy, nav[5])    # rib 2 (glazed specular highlight)
            c.p(6, yy, nav[3])    # flute groove
            c.p(7, yy, nav[4])    # rib 3
            c.p(8, yy, nav[2])    # flute groove
            c.p(9, yy, nav[3])    # rib 4
            c.p(10, yy, nav[1])   # deep shadow groove
        c.p(11, yy, nav[2])       # right reflected glaze edge
        c.p(12, yy, nav[0])       # right dark navy outline

    # Re-ensure front ellipse rim highlight at y=17
    c.hline(5, 8, 17, nav[5])
    c.p(9, 17, nav[4]); c.p(10, 17, nav[3])

    # Glazed cream-gold decorative ring near bottom following 3/4 curve (y=27..28)
    c.p(4, 27, crm[4]); c.p(11, 27, crm[2])
    c.hline(5, 10, 28, crm[4])
    c.p(5, 28, crm[5]); c.p(6, 28, crm[5]); c.p(10, 28, crm[2])

    # Curved elliptical base contour (y=29..30)
    c.p(4, 29, nav[0]); c.p(11, 29, nav[0])
    c.hline(5, 10, 29, nav[2])
    c.p(5, 29, nav[3]); c.p(6, 29, nav[3])
    c.hline(5, 10, 30, nav[0])

    return c.save("mo2k-c01-umbrella-stand")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-coat-rack-tree (1x3 = 16x48, Class C)
# Tall turned-wood coat tree stand draped with a beige trench coat, scarf, and tote bag on top hooks
# ---------------------------------------------------------------------------
def draw_coat_rack_tree() -> Path:
    c = Canvas(1, 3)  # 16x48
    ced = R["cedar"]
    wd = R["wood"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    brk = R["brick"]
    nav = R["navy"]
    yel = R["yellow"]
    sh = R["ink"][0]

    # Ground shadow under 3/4 splayed 4-leg base
    c.hline(4, 13, 44, sh)
    c.rect(3, 45, 14, 46, sh)
    c.hline(5, 13, 47, sh)

    # --- Splayed 3/4 Wooden Base Legs (y=39..46) ---
    # Rear splayed legs (higher & darker: x=3..6 and x=9..12, y=40..43)
    c.p(6, 40, wd[2]); c.p(5, 41, wd[2]); c.p(4, 42, wd[1]); c.p(3, 43, wd[0])
    c.p(9, 40, wd[2]); c.p(10, 41, wd[1]); c.p(11, 42, wd[1]); c.p(12, 43, wd[0])

    # Central turned column (x=7..8, y=2..43)
    for yy in range(5, 44):
        c.p(7, yy, ced[5])
        c.p(8, yy, wd[3])
    # Turned decorative wood collars along visible pole
    for cy in (6, 35, 39, 42):
        c.hline(6, 9, cy, ced[4])
        c.p(6, cy, ced[5]); c.p(9, cy, wd[2])

    # Front splayed arched legs (lower & brighter: x=2..6 and x=9..13, y=41..46)
    front_legs = [
        (6, 41, ced[4]), (5, 42, ced[5]), (4, 43, ced[5]), (3, 44, ced[4]), (2, 45, ced[4]),
        (6, 42, wd[2]), (5, 43, wd[2]), (4, 44, wd[2]), (3, 45, wd[1]), (2, 46, wd[0]), (3, 46, wd[0]),
        (9, 41, ced[3]), (10, 42, ced[4]), (11, 43, ced[4]), (12, 44, ced[3]), (13, 45, ced[3]),
        (9, 42, wd[1]), (10, 43, wd[2]), (11, 44, wd[1]), (12, 45, wd[1]), (13, 46, wd[0]), (12, 46, wd[0]),
    ]
    for lx, ly, lc in front_legs:
        c.p(lx, ly, lc)

    # Top turned acorn finial (x=6..9, y=1..5)
    c.hline(7, 8, 1, wd[1])
    c.hline(7, 8, 2, ced[6])
    c.rect(6, 3, 9, 4, ced[4])
    c.p(6, 3, ced[6]); c.p(7, 3, ced[5]); c.p(9, 4, wd[2])

    # Branching coat hooks (y=5..13) with brass ball tips
    # Left upper hook
    c.p(5, 6, ced[4]); c.p(4, 5, ced[5]); c.p(3, 4, yel[5])
    # Right upper hook
    c.p(10, 6, wd[3]); c.p(11, 5, ced[4]); c.p(12, 4, yel[4])
    # Right lower hook (for tote bag)
    c.p(9, 12, wd[3]); c.p(10, 11, ced[4]); c.p(11, 11, yel[4])

    # --- 1. Tote Bag Hanging on Right Hook (x=9..14, y=12..28) ---
    # Tan leather straps (y=12..18)
    c.vline(11, 12, 18, ced[5])
    c.vline(12, 13, 18, wd[3])
    # Navy canvas tote body (x=9..14, y=18..28)
    c.box(9, 18, 14, 28, nav[0], nav[3])
    c.vline(10, 19, 27, nav[4])
    c.hline(10, 13, 18, nav[4])
    # Cream canvas outer pocket on tote
    c.rect(10, 22, 13, 26, crm[4])
    c.hline(10, 13, 22, crm[5])
    c.p(13, 25, crm[3])

    # --- 2. Beige Trench Coat Draped Naturally on Left/Front (x=2..9, y=8..33) ---
    # Natural tapered shoulders -> cinched waist belt -> gently flared A-line hem (leaving pole y=34..43 exposed!)
    c.hline(5, 7, 8, crm[0])
    c.hline(4, 7, 9, crm[6]); c.p(3, 9, crm[0])
    # Upper torso & draped sleeve (y=10..19)
    c.rect(4, 10, 8, 19, crm[4])
    c.vline(3, 10, 19, crm[0])
    c.vline(3, 12, 18, crm[5]); c.vline(2, 12, 18, crm[0])  # outer draped sleeve curve
    c.vline(9, 11, 19, crm[0])
    # Cinched waist at y=20..21
    c.rect(4, 20, 8, 21, kin[3])
    c.hline(4, 7, 20, crm[5])
    c.p(3, 20, crm[0]); c.p(3, 21, crm[0]); c.p(9, 20, crm[0]); c.p(9, 21, crm[0])
    # Gently flared lower trench skirt (y=22..32)
    c.rect(3, 22, 8, 31, crm[4])
    c.vline(2, 23, 31, crm[0])
    c.vline(9, 22, 31, crm[0])
    # Natural wavy cloth hem at y=32..33
    c.hline(3, 5, 32, crm[5]); c.hline(3, 5, 33, crm[0])
    c.hline(6, 8, 31, kin[3]); c.hline(6, 8, 32, crm[0])

    # Trench coat lapel, sleeve fold, buttons & dangling belt tie
    c.vline(4, 13, 19, kin[3])           # sleeve crease shadow
    c.p(5, 10, crm[6]); c.p(6, 11, crm[6]); c.p(6, 12, kin[3])
    c.p(7, 10, kin[4]); c.p(7, 11, kin[2])
    for by in (15, 18, 24):
        c.p(6, by, wd[1])
    c.p(5, 22, crm[5]); c.p(5, 23, kin[3])  # dangling belt tie
    c.vline(4, 23, 31, crm[5])
    c.vline(7, 22, 30, kin[3])
    c.vline(8, 14, 30, kin[2])

    # --- 3. Crimson/Terracotta Plaid Scarf Draped Over Collar/Hook (x=6..11, y=7..21) ---
    c.hline(7, 10, 7, red[4])
    c.rect(7, 8, 10, 11, red[4])
    c.p(7, 8, red[5]); c.p(8, 9, brk[5]); c.p(10, 10, red[2])
    # Dangling scarf tail (x=8..10, y=12..21)
    for yy in range(12, 20):
        c.p(8, yy, red[5] if yy % 3 != 0 else brk[5])
        c.p(9, yy, red[3] if yy % 3 != 0 else yel[4])
        c.p(10, yy, red[1])
    # Scarf fringe tassels at y=20..21
    c.p(8, 20, crm[5]); c.p(9, 20, red[4]); c.p(10, 20, crm[4])
    c.p(8, 21, crm[4]); c.p(10, 21, crm[3])

    return c.save("mo2k-c01-coat-rack-tree")


def render_preview_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor inspection sheet on neutral slate background."""
    scale = 4
    pad = 24
    cols = 5
    cell_w = 48 * scale + pad
    cell_h = 48 * scale + pad + 16
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + pad, rows * cell_h + pad), (46, 48, 60, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, p in enumerate(paths):
        col = idx % cols
        row = idx // cols
        ox = pad + col * cell_w
        oy = pad + row * cell_h
        im = Image.open(p).convert("RGBA")
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        # Subtle tile-grid box showing exact w*16 x h*16 bounds
        bx = ox + (48 * scale - up.width) // 2
        by = oy + (48 * scale - up.height)
        draw.rectangle([bx - 1, by - 1, bx + up.width, by + up.height], outline=(82, 86, 104, 255))
        sheet.alpha_composite(up, (bx, by))
        label = p.stem.replace("mo2k-c01-", "")
        draw.text((ox + 4, oy + 48 * scale + 4), label, fill=(220, 224, 232, 255))

    out = BATCH_DIR / "preview_4x.png"
    sheet.save(out)
    return out


def main() -> None:
    paths = [
        draw_bookcase_tall(),
        draw_display_vitrine(),
        draw_china_cabinet(),
        draw_modular_cube_3x3(),
        draw_fireplace_modern(),
        draw_wall_shelf_unit(),
        draw_chest_living(),
        draw_shoe_cabinet_ent(),
        draw_umbrella_stand(),
        draw_coat_rack_tree(),
    ]
    preview = render_preview_4x(paths)
    print(f"Generated {len(paths)} pieces -> {PIECES_DIR}")
    print(f"Rendered 4x preview -> {preview}")


if __name__ == "__main__":
    main()
