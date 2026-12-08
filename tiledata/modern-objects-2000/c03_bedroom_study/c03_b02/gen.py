#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c03_b02.

Produces 10 bedroom/wardrobe/dresser/rack 3/4 pixel-art sprites locked 100%
to `harness/object-gen-v2/palettes/fable-city.json` with binary alpha (0/255)
and 0 pure-black pixels.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_4X_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


def add_wood_streaks_h(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, ramp: list, base_idx: int, seed: int = 0
) -> None:
    """Smooth 3-4px horizontal woodgrain streaks (no noisy 1px speckles)."""
    for y in range(y0, y1 + 1):
        band = x0 + ((y * 7 + seed * 3) % 6)
        while band + 2 <= x1:
            mode = ((band + y * 5 + seed) % 5)
            if mode == 0 and base_idx + 1 < len(ramp):
                c.hline(band, min(x1, band + 3), y, ramp[base_idx + 1])
            elif mode == 2 and base_idx - 1 >= 0:
                c.hline(band, min(x1, band + 2), y, ramp[base_idx - 1])
            band += 8


# ---------------------------------------------------------------------------
# 1. mo2k-c03-wardrobe-sliding (3x3 = 48x48, Class A)
#    Modern matte-cream and warm-oak 3-panel sliding wardrobe closet
#    with clean 6px top and vertical recessed pulls
# ---------------------------------------------------------------------------
def gen_wardrobe_sliding() -> Path:
    c = Canvas(3, 3)
    oak = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    st = R["steel"]
    sh = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 45, 46, 46, sh[1])
    c.hline(4, 45, 47, sh[2])
    c.vline(46, 8, 45, sh[2])

    # Strict vertical outer body (x=2..45, y=2..45)
    c.rect(2, 2, 45, 45, wd[1])

    # 6px horizontal top plane (y=3..8) + 1px front lip (y=8) + eave shadow (y=9..10)
    c.hline(2, 45, 2, wd[2])
    c.rect(3, 3, 44, 7, oak[5])
    add_wood_streaks_h(c, 4, 4, 43, 7, oak, 5, seed=2)
    c.hline(3, 44, 3, oak[6])
    c.vline(3, 3, 8, oak[6])
    c.vline(44, 3, 8, oak[4])
    c.hline(3, 44, 8, oak[6])       # crisp 1px front lip
    c.hline(3, 44, 9, wd[1])        # deep eave shadow
    c.hline(3, 44, 10, wd[2])

    # Left & right vertical oak side stiles (strictly vertical!)
    c.rect(3, 10, 4, 43, oak[4])
    c.vline(3, 10, 43, oak[5])
    c.rect(43, 10, 44, 43, oak[3])
    c.vline(44, 10, 43, wd[2])

    # Aluminum top & bottom sliding tracks
    c.hline(5, 42, 11, st[2])
    c.hline(5, 42, 12, st[4])
    c.hline(5, 42, 41, st[3])
    c.hline(5, 42, 42, st[1])

    # Plinth base (y=43..45)
    c.rect(3, 43, 44, 44, oak[3])
    c.hline(3, 44, 43, oak[4])
    c.hline(4, 43, 45, wd[0])

    # 3 Equal Sliding Door Panels:
    # Left (x=5..17, front track), Center (x=18..29, recessed rear track), Right (x=30..42, front track)
    # 1) Center recessed panel (x=18..29)
    c.rect(18, 13, 29, 40, cr[4])
    c.hline(18, 29, 13, cr[3])
    c.hline(18, 29, 21, cr[3])
    c.rect(18, 23, 29, 27, oak[4])
    add_wood_streaks_h(c, 18, 24, 29, 26, oak, 4, seed=4)
    c.hline(18, 29, 23, wd[2])
    c.hline(18, 29, 27, oak[5])
    c.hline(18, 29, 33, cr[3])

    # 2) Left foreground sliding panel (x=5..17)
    c.rect(5, 13, 17, 40, cr[5])
    c.vline(5, 13, 40, cr[6])
    c.hline(5, 17, 13, cr[6])
    c.hline(5, 17, 21, cr[4])
    c.rect(5, 23, 17, 27, oak[5])
    add_wood_streaks_h(c, 5, 24, 16, 26, oak, 5, seed=1)
    c.hline(5, 17, 23, oak[3])
    c.hline(5, 17, 27, oak[6])
    c.hline(5, 17, 33, cr[4])
    c.vline(17, 13, 40, st[3])      # metal stile trim
    c.vline(18, 13, 40, cr[2])      # overlap shadow onto center door!
    c.vline(18, 23, 27, wd[2])

    # 3) Right foreground sliding panel (x=30..42)
    c.rect(30, 13, 42, 40, cr[5])
    c.rect(39, 13, 42, 40, cr[4])
    c.hline(30, 42, 13, cr[6])
    c.hline(30, 42, 21, cr[4])
    c.rect(30, 23, 42, 27, oak[4])
    add_wood_streaks_h(c, 31, 24, 41, 26, oak, 4, seed=7)
    c.hline(30, 42, 23, oak[3])
    c.hline(30, 42, 27, oak[5])
    c.hline(30, 42, 33, cr[4])
    c.vline(30, 13, 40, st[4])      # left edge catchlight of right panel
    c.vline(29, 13, 40, cr[2])      # recessed shadow seam on center door
    c.vline(29, 23, 27, wd[2])

    # Clean recessed vertical pulls on each of the 3 doors (left x=14, center x=20, right x=33)
    for px_x in (14, 20, 33):
        c.vline(px_x, 22, 29, st[1])
        c.vline(px_x + 1, 22, 29, st[5])
        c.p(px_x, 22, st[0])
        c.p(px_x, 29, st[3])

    return c.save("mo2k-c03-wardrobe-sliding")


# ---------------------------------------------------------------------------
# 2. mo2k-c03-wardrobe-open (3x3 = 48x48, Class C)
#    Walk-in closet system rack hung with neatly color-sorted shirts, coats,
#    folded sweaters, and lower shoe shelves
# ---------------------------------------------------------------------------
def gen_wardrobe_open() -> Path:
    c = Canvas(3, 3)
    kr = R["kuro"]
    st = R["steel"]
    oak = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    bl = R["blue"]
    nv = R["navy"]
    md = R["midori"]
    ch = R["cha"]
    pk = R["pink"]
    rt = R["rooftile"]
    yl = R["yellow"]
    sw = R["straw"]
    sh = R["asphalt"]

    # Ground shadow under frame and bottom shelves
    c.rect(3, 44, 45, 46, sh[1])
    c.hline(4, 45, 47, sh[2])

    # Open walk-in backing panel
    c.rect(4, 7, 43, 43, cr[1])
    c.rect(5, 8, 17, 42, cr[2])
    c.rect(19, 8, 31, 42, cr[2])
    c.rect(33, 8, 42, 42, cr[2])
    c.rect(5, 8, 42, 10, cr[0])

    # Top full-width shelf (3/4 shelf: y=5..7 + eave y=8)
    c.rect(2, 5, 45, 6, oak[5])
    c.hline(2, 45, 5, oak[6])
    c.hline(2, 45, 7, oak[4])
    c.hline(2, 45, 8, wd[1])

    # Top-shelf storage boxes & folded throw (y=1..5)
    c.rect(5, 2, 13, 5, cr[5])
    c.hline(5, 13, 1, cr[6])
    c.vline(13, 2, 5, cr[3])
    c.rect(8, 3, 10, 4, wd[2])

    c.rect(15, 2, 23, 5, sw[3])
    c.hline(15, 23, 1, sw[4])
    for bx in range(16, 23, 2):
        c.p(bx, 3, sw[2])
        c.p(bx + 1, 4, sw[4])
    c.rect(18, 3, 20, 4, wd[1])

    c.rect(25, 2, 32, 5, nv[3])
    c.hline(25, 32, 1, nv[4])
    c.hline(25, 32, 2, wh[5])

    c.rect(34, 3, 42, 5, rt[4])
    c.hline(34, 42, 3, rt[5])
    c.rect(35, 1, 41, 2, cr[5])
    c.hline(35, 41, 1, cr[6])

    # Slim matte-black steel vertical posts
    for px_x in (3, 18, 32, 43):
        c.vline(px_x, 4, 45, kr[1])
        c.vline(px_x + 1, 4, 45, kr[3])
        c.p(px_x, 4, st[4])
        c.hline(px_x, px_x + 1, 45, st[2])

    # --- LEFT BAY (x=5..17): Organic hanging shirts & trench coat + 2 shoe shelves ---
    c.hline(5, 17, 10, st[5])
    c.hline(5, 17, 11, st[2])
    for hx in (7, 10, 14):
        c.p(hx, 9, st[4])
        c.hline(hx - 1, hx + 1, 11, oak[4])

    # Garment 1 (x=5..8, y=12..25): Crisp white dress shirt with collar & sleeve
    c.rect(5, 13, 8, 25, wh[5])
    c.hline(6, 7, 12, wh[6])
    c.p(7, 13, cr[2])               # V-collar shadow
    c.vline(5, 13, 24, wh[6])
    c.vline(8, 13, 25, wh[3])
    c.p(5, 25, cr[2])               # curved shirt tail

    # Garment 2 (x=8..11, y=12..24): Sky-blue Oxford shirt (slightly shorter)
    c.rect(8, 13, 11, 23, bl[4])
    c.hline(9, 10, 12, bl[5])
    c.p(10, 13, bl[2])
    c.vline(9, 14, 23, bl[5])
    c.vline(11, 13, 23, bl[2])
    c.hline(9, 10, 24, bl[3])

    # Garment 3 (x=12..17, y=12..31): Belted camel wool trench coat with lapel & sleeve!
    c.rect(12, 13, 17, 30, ch[5])
    c.hline(13, 16, 12, ch[6])      # shoulders
    c.p(14, 13, wh[5])              # inner scarf/shirt peek
    c.p(14, 14, ch[3])              # lapel notch
    c.vline(12, 13, 29, ch[6])      # lit outer sleeve
    c.vline(13, 16, 29, ch[4])      # sleeve crease
    c.vline(17, 13, 30, ch[3])
    c.hline(12, 17, 21, ch[3])      # trench waist belt
    c.p(15, 21, yl[4])              # brass belt buckle
    for by in (17, 24, 27):
        c.p(15, by, wd[2])          # coat buttons
    c.hline(13, 16, 31, ch[4])

    # Left bay shoe shelves (y=35 and y=42)
    for sy in (35, 42):
        c.hline(5, 17, sy, oak[5])
        c.hline(5, 17, sy + 1, wd[2])
    c.rect(6, 33, 8, 34, wh[6])
    c.rect(9, 33, 11, 34, wh[5])
    c.p(7, 33, rt[3])
    c.rect(13, 33, 16, 34, wd[3])
    c.hline(13, 15, 33, oak[4])
    c.rect(6, 40, 10, 41, nv[3])
    c.hline(6, 10, 41, wh[5])
    c.rect(12, 38, 16, 41, kr[1])
    c.vline(12, 38, 40, kr[3])

    # --- CENTER BAY (x=20..31): Cropped cardigan, pleated blouse, blazer + 2-drawer unit ---
    c.hline(20, 31, 10, st[5])
    c.hline(20, 31, 11, st[2])
    for hx in (22, 26, 29):
        c.p(hx, 9, st[4])
        c.hline(hx - 1, hx + 1, 11, oak[4])

    # Rose knit cardigan (x=20..23, y=12..22)
    c.rect(20, 13, 23, 22, pk[4])
    c.hline(21, 22, 12, pk[5])
    c.vline(20, 13, 22, pk[5])
    c.vline(23, 13, 22, pk[2])
    c.p(22, 16, wh[5])
    c.p(22, 19, wh[5])

    # Cream silk blouse (x=24..27, y=12..24)
    c.rect(24, 13, 27, 24, cr[5])
    c.hline(25, 26, 12, cr[6])
    c.vline(24, 13, 24, cr[6])
    c.vline(26, 15, 24, cr[4])
    c.vline(27, 13, 24, cr[3])

    # Navy tailored blazer (x=28..31, y=12..24)
    c.rect(28, 13, 31, 24, nv[3])
    c.hline(29, 30, 12, nv[4])
    c.p(29, 13, wh[6])
    c.vline(28, 13, 24, nv[4])
    c.vline(31, 13, 24, nv[1])

    # Center wooden 2-drawer insert (y=26..37)
    c.rect(20, 26, 31, 27, oak[5])
    c.hline(20, 31, 26, oak[6])
    c.rect(20, 28, 31, 32, oak[4])
    c.hline(20, 31, 28, wd[2])
    c.hline(24, 27, 30, yl[4])
    c.rect(20, 33, 31, 37, oak[4])
    c.hline(20, 31, 33, wd[2])
    c.hline(24, 27, 35, yl[4])
    c.hline(20, 31, 38, wd[1])

    # Bottom shelf (y=42)
    c.hline(20, 31, 42, oak[5])
    c.hline(20, 31, 43, wd[2])
    c.rect(21, 39, 27, 41, cr[5])
    c.hline(21, 27, 39, rt[3])
    c.rect(28, 39, 30, 41, ch[4])

    # --- RIGHT BAY (x=34..42): 4 Cubby shelves ---
    for sy in (17, 25, 34, 42):
        c.hline(34, 42, sy, oak[5])
        c.hline(34, 42, sy + 1, wd[2])

    # Cubby 1: Stacked folded knit sweaters
    c.rect(35, 15, 41, 16, rt[4])
    c.hline(35, 41, 15, rt[5])
    c.rect(35, 13, 41, 14, cr[5])
    c.hline(35, 41, 13, cr[6])
    c.rect(35, 11, 41, 12, yl[3])
    c.hline(35, 41, 11, yl[4])

    # Cubby 2: Structured leather handbag
    c.rect(35, 21, 41, 24, R["aka"][3])
    c.hline(35, 41, 21, R["aka"][4])
    c.vline(35, 21, 24, R["aka"][5])
    c.p(38, 22, yl[4])
    c.hline(37, 39, 19, R["aka"][2])
    c.p(36, 20, R["aka"][2])
    c.p(40, 20, R["aka"][2])

    # Cubby 3: Folded denim & sage knit stacks
    c.rect(35, 31, 41, 33, bl[1])
    c.hline(35, 41, 31, bl[2])
    c.rect(35, 29, 41, 30, bl[3])
    c.hline(35, 41, 29, bl[4])
    c.rect(35, 27, 41, 28, md[4])

    # Cubby 4: Woven basket
    c.rect(35, 37, 41, 41, sw[3])
    c.hline(35, 41, 37, sw[4])
    for bx in range(35, 41, 2):
        c.p(bx, 39, sw[2])
        c.p(bx + 1, 40, sw[4])

    return c.save("mo2k-c03-wardrobe-open")


# ---------------------------------------------------------------------------
# 3. mo2k-c03-wardrobe-glass (2x3 = 32x48, Class A)
#    Luxury dark-walnut glass-door wardrobe with warm interior LED
#    highlighting tailored jackets and handbags
# ---------------------------------------------------------------------------
def gen_wardrobe_glass() -> Path:
    c = Canvas(2, 3)
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    nv = R["navy"]
    gl = R["glass"]
    kr = R["kuro"]
    sh = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 45, 30, 46, sh[1])
    c.hline(4, 29, 47, sh[2])
    c.vline(30, 9, 45, sh[2])

    # Strict vertical Class A cabinet body (x=2..29, y=2..45)
    c.rect(2, 2, 29, 45, dw[1])

    # 6px horizontal dark-walnut top plane (y=3..8) + 1px front lip (y=8) + eave shadow (y=9..10)
    c.hline(2, 29, 2, dw[2])
    c.rect(3, 3, 28, 7, dw[4])
    add_wood_streaks_h(c, 4, 4, 27, 7, dw, 4, seed=5)
    c.hline(3, 28, 3, dw[5])
    c.vline(3, 3, 8, dw[5])
    c.vline(28, 3, 8, dw[3])
    c.hline(3, 28, 8, wd[5])        # crisp 1px bright walnut front lip
    c.hline(3, 28, 9, dw[0])        # deep eave shadow
    c.hline(3, 28, 10, dw[1])

    # Outer dark-walnut side stiles
    c.rect(3, 10, 4, 43, dw[3])
    c.vline(3, 10, 43, dw[4])
    c.rect(27, 10, 28, 43, dw[2])

    # Plinth base (y=43..45)
    c.rect(3, 43, 28, 44, dw[3])
    c.hline(3, 28, 43, dw[4])
    c.hline(4, 27, 45, dw[0])

    # Door frames
    c.box_outline(4, 10, 15, 42, kr[1])
    c.box_outline(16, 10, 27, 42, kr[1])
    c.vline(15, 10, 42, dw[1])
    c.vline(16, 10, 42, kr[2])

    for x0, x1 in ((5, 14), (17, 26)):
        c.rect(x0, 11, x1, 16, og[3])
        c.rect(x0, 17, x1, 25, ch[4])
        c.rect(x0, 26, x1, 32, ch[3])
        c.rect(x0, 33, x1, 41, ch[2])
        c.hline(x0, x1, 11, yl[5])
        c.hline(x0, x1, 12, yl[4])
        c.vline(x0, 12, 39, og[4])
        c.hline(x0 + 1, x1, 13, yl[3])

    # Left Door: Tailored camel coat + charcoal blazer + luxury tan handbag
    c.rect(6, 15, 9, 30, ch[6])
    c.hline(7, 8, 14, ch[6])
    c.vline(6, 15, 30, cr[5])
    c.vline(9, 15, 30, ch[4])
    c.p(7, 15, wh[5])

    c.rect(10, 15, 13, 28, kr[3])
    c.hline(11, 12, 14, kr[4])
    c.vline(10, 15, 28, kr[4])
    c.vline(13, 15, 28, kr[1])
    c.p(11, 15, wh[6])
    c.p(11, 16, R["red"][3])

    c.hline(5, 14, 32, dw[4])
    c.hline(5, 14, 33, yl[4])
    c.rect(7, 36, 12, 40, ch[5])
    c.hline(7, 12, 36, ch[6])
    c.hline(8, 11, 35, yl[3])
    c.p(9, 38, yl[5])

    # Right Door: Navy suit jacket + burgundy silk dress + cream tote & watch box
    c.rect(18, 15, 21, 28, nv[3])
    c.hline(19, 20, 14, nv[4])
    c.vline(18, 15, 28, nv[4])
    c.vline(21, 15, 28, nv[1])
    c.p(19, 15, wh[6])

    c.rect(22, 15, 25, 27, R["aka"][4])
    c.hline(23, 24, 14, R["aka"][5])
    c.vline(22, 15, 27, R["aka"][5])
    c.vline(25, 15, 27, R["aka"][2])

    c.hline(17, 26, 32, dw[4])
    c.hline(17, 26, 33, yl[4])
    c.rect(18, 36, 22, 40, cr[5])
    c.hline(18, 22, 36, cr[6])
    c.hline(19, 21, 35, wd[3])
    c.p(20, 37, yl[4])
    c.rect(23, 38, 25, 40, dw[3])
    c.hline(23, 25, 38, yl[3])

    # Smoked-glass diagonal reflections
    for gx, gy in (
        (6, 17), (7, 16), (8, 15),
        (9, 24), (10, 23), (11, 22), (12, 21),
        (7, 34), (8, 33),
        (19, 18), (20, 17), (21, 16),
        (21, 26), (22, 25), (23, 24), (24, 23),
        (19, 35), (20, 34),
    ):
        c.p(gx, gy, gl[6])
    c.vline(14, 12, 40, gl[2])
    c.vline(26, 12, 40, gl[2])

    # Brushed-brass vertical handles
    c.vline(14, 23, 29, yl[4])
    c.p(14, 23, yl[5])
    c.vline(17, 23, 29, yl[4])
    c.p(17, 23, yl[5])

    return c.save("mo2k-c03-wardrobe-glass")


# ---------------------------------------------------------------------------
# 4. mo2k-c03-dresser-tall-5d (2x3 = 32x48, Class A)
#    Tall Scandinavian oak 5-drawer chest with brass knobs,
#    top tray holding perfume bottle and watch
# ---------------------------------------------------------------------------
def gen_dresser_tall_5d() -> Path:
    c = Canvas(2, 3)
    oak = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    yl = R["yellow"]
    og = R["orange"]
    gl = R["glass"]
    wh = R["white"]
    cr = R["cream"]
    sh = R["asphalt"]

    # Grounded shadow
    c.rect(4, 44, 28, 46, sh[1])
    c.hline(5, 27, 47, sh[2])

    # Scandinavian tapered oak legs (rear darker/higher, front brighter/lower)
    c.rect(6, 42, 7, 43, wd[1])
    c.rect(24, 42, 25, 43, wd[1])
    c.rect(4, 42, 6, 45, oak[4])
    c.vline(4, 42, 45, oak[5])
    c.rect(25, 42, 27, 45, oak[3])
    c.vline(27, 42, 45, wd[2])

    # Strict vertical Class A chest body (x=3..28, y=5..42)
    c.rect(3, 5, 28, 42, wd[2])

    # 6px horizontal Scandinavian oak top plane (y=6..11) + 1px front lip (y=11) + eave shadow (y=12)
    c.hline(3, 28, 5, wd[3])
    c.rect(4, 6, 27, 10, oak[5])
    add_wood_streaks_h(c, 5, 7, 26, 10, oak, 5, seed=2)
    c.hline(4, 27, 6, oak[6])
    c.vline(4, 6, 11, oak[6])
    c.vline(27, 6, 11, oak[4])
    c.hline(4, 27, 11, oak[6])      # crisp 1px front lip
    c.hline(3, 28, 12, wd[1])       # eave shadow

    # Top Tray with Perfume Bottle & Watch
    c.rect(6, 8, 18, 9, dw[3])
    c.hline(6, 18, 7, dw[4])
    c.hline(6, 18, 10, oak[4])
    # Amber crystal perfume bottle
    c.rect(8, 5, 11, 8, og[4])
    c.vline(8, 5, 8, yl[5])
    c.vline(11, 5, 8, og[2])
    c.hline(8, 11, 4, gl[6])
    c.rect(9, 2, 10, 3, yl[4])
    c.p(9, 2, yl[5])
    # Wristwatch on tray
    c.hline(13, 17, 8, wd[1])
    c.rect(14, 8, 16, 9, wh[6])
    c.p(15, 8, yl[4])
    # Small ceramic ring dish on right
    c.hline(22, 25, 8, cr[6])
    c.hline(22, 25, 9, cr[4])
    c.p(23, 8, yl[4])

    # Side vertical frame stiles
    c.vline(4, 13, 41, oak[5])
    c.vline(27, 13, 41, oak[3])

    # 5 Stacked Drawers (y=13..41) with silky horizontal oak streaks
    drawer_rows = [(13, 17), (19, 23), (25, 29), (31, 35), (37, 41)]
    for idx, (y0, y1) in enumerate(drawer_rows):
        c.rect(5, y0, 26, y1, oak[4])
        add_wood_streaks_h(c, 6, y0 + 1, 25, y1, oak, 4, seed=idx * 3 + 1)
        c.hline(5, 26, y0, oak[5])
        c.vline(5, y0, y1, oak[5])
        c.vline(26, y0, y1, oak[3])
        if y1 + 1 <= 41:
            c.hline(4, 27, y1 + 1, wd[1])
        for kx in (9, 21):
            ky = y0 + 2
            c.p(kx, ky, yl[5])
            c.p(kx + 1, ky, yl[3])
            c.p(kx + 1, ky + 1, wd[2])

    c.hline(3, 28, 42, wd[1])

    return c.save("mo2k-c03-dresser-tall-5d")


# ---------------------------------------------------------------------------
# 5. mo2k-c03-dresser-wide-6d (3x2 = 48x32, Class A)
#    Clean matte-white 6-drawer wide bedroom dresser topped with
#    framed photo, jewelry box, and small potted succulent
# ---------------------------------------------------------------------------
def gen_dresser_wide_6d() -> Path:
    c = Canvas(3, 2)
    wh = R["white"]
    cw = R["coolwhite"]
    oak = R["cedar"]
    pk = R["pink"]
    yl = R["yellow"]
    bl = R["blue"]
    br = R["brick"]
    md = R["midori"]
    fl = R["foliage"]
    sh = R["asphalt"]

    # Ground contact shadow
    c.rect(3, 29, 46, 30, sh[1])
    c.hline(4, 45, 31, sh[2])
    c.vline(46, 9, 29, sh[2])

    # Strict vertical Class A wide dresser body (x=2..45, y=4..29)
    c.rect(2, 4, 45, 29, cw[0])

    # 6px horizontal matte-white top plane (y=5..10) + 1px front lip (y=10) + eave shadow (y=11)
    c.hline(2, 45, 4, cw[1])
    c.rect(3, 5, 44, 9, wh[5])
    c.hline(3, 44, 5, wh[6])
    c.vline(3, 5, 10, wh[6])
    c.vline(44, 5, 10, wh[4])
    c.hline(3, 44, 10, wh[6])       # crisp 1px front lip
    c.hline(3, 44, 11, cw[1])       # eave shadow

    # Top Props
    # 1) Left (x=6..12, y=2..8): Warm oak framed photo
    c.hline(7, 13, 8, wh[3])
    c.rect(6, 2, 12, 7, oak[4])
    c.hline(6, 12, 2, oak[5])
    c.vline(6, 2, 7, oak[5])
    c.rect(7, 3, 11, 6, wh[6])
    c.rect(8, 3, 10, 4, bl[4])
    c.rect(8, 5, 10, 6, md[4])
    c.p(9, 4, yl[5])

    # 2) Center (x=19..27, y=4..8): Dusty-rose velvet & brass jewelry box
    c.hline(19, 28, 9, wh[3])
    c.rect(19, 4, 27, 6, pk[4])
    c.hline(19, 27, 4, pk[5])
    c.vline(19, 4, 8, pk[5])
    c.rect(19, 7, 27, 8, pk[3])
    c.vline(27, 4, 8, pk[2])
    c.hline(19, 27, 6, yl[3])       # brass rim
    c.p(23, 6, yl[5])               # gold clasp
    c.p(21, 7, wh[6])               # pearl strand peek
    c.p(22, 8, wh[6])

    # 3) Right (x=35..40, y=2..8): Terracotta mini pot with plump rosette succulent
    c.hline(35, 41, 8, wh[3])
    c.rect(35, 5, 40, 8, br[5])
    c.vline(35, 5, 8, br[6])
    c.vline(40, 5, 8, br[3])
    c.hline(35, 40, 5, br[6])
    c.rect(36, 3, 39, 4, md[4])
    c.hline(36, 39, 2, md[5])
    c.p(37, 2, md[6])
    c.p(35, 4, fl[4])
    c.p(40, 4, fl[3])
    c.p(38, 4, fl[2])

    # Vertical side stiles & center divider
    c.vline(3, 12, 27, wh[6])
    c.vline(44, 12, 27, wh[3])
    c.vline(23, 12, 27, cw[2])
    c.vline(24, 12, 27, wh[5])

    # 6 Drawers: 2 columns x 3 rows
    rows = [(12, 16), (18, 22), (24, 27)]
    for y0, y1 in rows:
        for x0, x1, shade_bias in ((4, 22, 0), (25, 43, 1)):
            c.rect(x0, y0, x1, y1, wh[5] if shade_bias == 0 else wh[4])
            if shade_bias == 1:
                c.rect(x0, y0, x1 - 4, y1, wh[5])
            c.hline(x0, x1, y0, wh[6])
            c.vline(x0, y0, y1, wh[6])
            c.vline(x1, y0, y1, wh[3])
            hx0 = (x0 + x1) // 2 - 3
            hx1 = hx0 + 6
            hy = y0 + 1
            c.hline(hx0, hx1, hy, cw[1])
            c.hline(hx0, hx1, hy + 1, cw[4])
        if y1 + 1 <= 27:
            c.hline(3, 44, y1 + 1, cw[1])

    # Plinth base
    c.hline(3, 44, 28, wh[3])
    c.hline(3, 44, 29, cw[0])

    return c.save("mo2k-c03-dresser-wide-6d")


# ---------------------------------------------------------------------------
# 6. mo2k-c03-garment-rack-blk (2x3 = 32x48, Class C)
#    Minimalist matte-black steel rolling clothes rack hung with
#    denim jacket, white tee, hoodie, and sneakers below
# ---------------------------------------------------------------------------
def gen_garment_rack_blk() -> Path:
    c = Canvas(2, 3)
    kr = R["kuro"]
    st = R["steel"]
    bl = R["blue"]
    wh = R["white"]
    rt = R["rooftile"]
    yl = R["yellow"]
    rd = R["red"]
    oak = R["cedar"]
    sh = R["asphalt"]

    # Ground shadow matching 3/4 base footprint
    c.rect(3, 43, 29, 45, sh[1])
    c.hline(5, 28, 46, sh[2])

    # 3/4 Base frame & caster wheels (rear wheel higher y=39..41, front wheel lower y=43..45)
    c.hline(5, 26, 39, kr[1])
    c.hline(5, 26, 40, kr[2])
    for sx in (4, 26):
        c.rect(sx + 1, 40, sx + 2, 41, kr[0])
        c.p(sx + 1, 39, kr[2])
        c.p(sx + 1, 40, kr[2])
        c.p(sx, 41, kr[2])
        c.p(sx, 42, st[2])
        c.rect(sx, 43, sx + 1, 45, kr[0])
        c.p(sx, 43, st[3])

    # Vertical tubular uprights (x=4..5 and x=26..27, y=5..42)
    for ux in (4, 26):
        c.vline(ux, 5, 42, kr[2])
        c.vline(ux + 1, 5, 42, kr[0])
        c.vline(ux, 6, 20, st[2])

    # Top horizontal garment bar (y=5..6)
    c.hline(4, 27, 5, st[4])
    c.hline(4, 27, 6, kr[1])
    c.p(3, 5, st[3])
    c.p(28, 5, st[2])

    # Front bottom shoe bar (y=42)
    c.hline(4, 27, 42, st[2])
    c.hline(4, 27, 43, kr[0])

    # Hangers along top bar
    for hx in (9, 15, 21):
        c.p(hx, 4, st[4])
        c.p(hx, 7, oak[4])
        c.hline(hx - 1, hx + 1, 8, oak[4])

    # --- Garment 1 (Left, x=6..12, y=8..28): Classic Indigo Denim Jacket ---
    c.hline(7, 11, 8, bl[4])        # sloped shoulders + denim collar
    c.rect(6, 9, 12, 26, bl[2])
    c.rect(6, 10, 7, 28, bl[3])     # left hanging sleeve
    c.vline(6, 10, 27, bl[4])
    c.vline(8, 12, 26, bl[1])       # sleeve-body seam
    c.vline(12, 10, 27, bl[1])      # right sleeve
    c.p(9, 9, bl[0])                # collar neck V
    for by in (12, 16, 20, 24):
        c.p(9, by, yl[4])           # brass buttons
    c.hline(10, 11, 13, bl[4])      # chest flap pocket
    c.hline(8, 11, 26, bl[1])

    # --- Garment 2 (Center, x=13..18, y=8..25): Crisp White Graphic Tee ---
    c.hline(14, 17, 8, wh[6])       # natural tee shoulders
    c.rect(13, 9, 18, 25, wh[5])
    c.vline(13, 10, 16, wh[6])      # short tee sleeve
    c.vline(13, 17, 24, wh[6])
    c.vline(16, 12, 25, wh[4])
    c.vline(18, 10, 25, wh[3])
    c.p(15, 9, wh[3])               # crew neck
    c.hline(14, 16, 13, rd[3])
    c.hline(14, 16, 14, yl[4])
    c.hline(14, 16, 15, bl[3])
    c.hline(14, 17, 25, wh[3])

    # --- Garment 3 (Right, x=18..25, y=7..31): Cozy Terracotta Pullover Hoodie ---
    c.rect(19, 7, 23, 9, rt[4])     # plump hood
    c.hline(20, 22, 7, rt[5])
    c.p(21, 8, rt[2])
    c.rect(18, 10, 25, 30, rt[3])
    c.rect(18, 10, 22, 29, rt[4])
    c.vline(18, 11, 29, rt[5])
    c.vline(23, 12, 30, rt[2])
    c.vline(25, 11, 30, rt[1])
    c.vline(20, 10, 15, wh[6])      # drawstrings
    c.vline(22, 10, 14, wh[5])
    c.hline(19, 23, 22, rt[5])      # kangaroo pocket
    c.vline(19, 23, 27, rt[2])
    c.vline(23, 23, 27, rt[2])
    c.hline(19, 24, 30, rt[2])

    # --- Bottom Shoe Rack Contents (y=38..41): Sneakers & Rolled Gym Bag ---
    c.rect(7, 39, 10, 41, wh[5])
    c.hline(7, 10, 41, wh[6])
    c.p(8, 39, rd[3])
    c.p(9, 38, wh[6])
    c.rect(11, 39, 14, 41, wh[4])
    c.hline(11, 14, 41, wh[6])
    c.p(12, 39, rd[3])
    c.rect(16, 39, 18, 41, kr[2])
    c.hline(16, 18, 41, wh[5])
    c.rect(19, 39, 21, 41, kr[1])
    c.hline(19, 21, 41, wh[4])
    c.rect(22, 38, 25, 41, R["midori"][3])
    c.hline(22, 25, 38, R["midori"][4])

    return c.save("mo2k-c03-garment-rack-blk")


# ---------------------------------------------------------------------------
# 7. mo2k-c03-garment-rack-wood (2x3 = 32x48, Class C)
#    Warm birch A-frame wooden clothing stand draped with
#    linen dresses, tote bag, and woven bottom basket
# ---------------------------------------------------------------------------
def gen_garment_rack_wood() -> Path:
    c = Canvas(2, 3)
    oak = R["cedar"]
    wd = R["wood"]
    cr = R["cream"]
    kn = R["kinari"]
    md = R["midori"]
    fl = R["foliage"]
    sw = R["straw"]
    sh = R["asphalt"]

    # Ground shadow matching A-frame footprint
    c.rect(2, 43, 29, 45, sh[1])
    c.hline(3, 28, 46, sh[2])

    # Rear angled A-frame legs (sloping backward/inward for genuine A-frame triangle in 3/4!)
    for y in range(6, 42):
        # Left rear leg slopes from x=7 at top (y=6) to x=9 at rear foot (y=41)
        lx = 7 + (y - 6) // 16
        c.p(lx, y, oak[2])
        c.p(lx + 1, y, wd[2])
        # Right rear leg slopes from x=24 at top (y=6) to x=26 at rear foot (y=41)
        rx = 24 + (y - 6) // 16
        c.p(rx, y, oak[2])
        c.p(rx + 1, y, wd[1])

    # Slatted birch bottom shelf (y=38..41, spanning between front & rear A-frame legs)
    c.rect(6, 38, 26, 39, oak[4])
    c.hline(6, 26, 38, oak[5])
    c.hline(6, 26, 39, wd[2])
    c.hline(4, 25, 40, oak[5])
    c.hline(4, 25, 41, oak[3])

    # Side A-frame crossbars connecting front leg to rear leg at y=38..40
    c.hline(4, 9, 39, oak[4])
    c.hline(24, 27, 39, oak[3])

    # Woven rattan basket on bottom shelf (x=8..19, y=32..39)
    c.rect(8, 33, 19, 39, sw[3])
    c.hline(8, 19, 33, sw[5])
    c.vline(8, 33, 39, sw[4])
    c.vline(19, 33, 39, sw[1])
    for by in range(34, 39):
        for bx in range(9, 19):
            if (bx + by) % 2 == 0:
                c.p(bx, by, sw[4] if bx < 15 else sw[3])
            else:
                c.p(bx, by, sw[2])
    c.rect(10, 31, 16, 32, cr[5])
    c.hline(10, 16, 31, cr[6])
    # Tan leather mules next to basket (x=20..23, y=37..39)
    c.rect(20, 37, 21, 39, oak[4])
    c.p(20, 37, oak[5])
    c.rect(22, 37, 23, 39, oak[3])

    # Top horizontal wooden dowel rail (y=5..6, x=4..27)
    c.hline(4, 27, 5, oak[6])
    c.hline(4, 27, 6, oak[4])
    c.p(3, 5, oak[5])
    c.p(3, 6, oak[3])
    c.p(28, 5, oak[5])
    c.p(28, 6, oak[3])

    # Wooden hangers
    for hx in (11, 18):
        c.p(hx, 4, R["steel"][4])
        c.hline(hx - 2, hx + 2, 7, oak[4])

    # --- Linen Dress 1 (Left-center, x=8..14, y=8..32): Airy Cream Midi Linen Dress ---
    c.p(9, 8, cr[6])                # left shoulder strap
    c.p(13, 8, cr[4])               # right shoulder strap
    c.rect(9, 9, 13, 16, cr[5])     # bodice
    c.rect(8, 17, 14, 31, cr[5])    # flared midi skirt
    c.vline(9, 9, 16, cr[6])
    c.vline(8, 17, 31, cr[6])
    c.vline(11, 16, 31, cr[4])
    c.vline(12, 16, 31, cr[6])
    c.vline(13, 9, 16, cr[3])
    c.vline(14, 17, 31, cr[3])
    c.hline(9, 13, 16, oak[4])      # woven waist belt
    for by in (11, 14, 19, 23, 27):
        c.p(11, by, wd[3])
    c.hline(8, 13, 32, cr[4])

    # --- Linen Dress 2 (Right-center, x=15..22, y=8..30): Sage-Green Linen Wrap Dress ---
    c.p(16, 8, md[5])               # shoulder straps
    c.p(20, 8, md[3])
    c.rect(16, 9, 21, 15, md[4])
    c.rect(15, 16, 22, 29, md[4])
    c.vline(16, 9, 15, md[5])
    c.vline(15, 16, 29, md[5])
    c.vline(18, 12, 29, md[3])
    c.vline(19, 14, 29, md[5])
    c.vline(21, 9, 15, md[2])
    c.vline(22, 16, 29, md[2])
    c.p(18, 9, kn[5])
    c.hline(16, 21, 15, md[5])
    c.p(17, 16, md[5])
    c.hline(16, 21, 30, md[3])

    # Front angled A-frame wooden uprights (sloping outward from top x=6 / x=24 down to front feet x=3 / x=25!)
    for y in range(3, 45):
        # Left front leg: x=6 at y=3 -> x=3 at y=44
        lfx = 6 - ((y - 3) * 3) // 42
        c.p(lfx, y, oak[6])
        c.p(lfx + 1, y, oak[5])
        # Right front leg: x=24 at y=3 -> x=25 at y=44 (3/4 foreshortened front-right A-leg)
        rfx = 24 + ((y - 3) * 1) // 28
        c.p(rfx, y, oak[5])
        c.p(rfx + 1, y, oak[4])
    c.p(7, 6, wd[2])                # wooden dowel joint bolts
    c.p(25, 6, wd[2])

    # Side peg on right upright + Hanging Botanical Canvas Eco Tote Bag (x=23..29, y=13..28)
    c.p(27, 12, oak[5])
    c.vline(25, 13, 18, kn[4])
    c.vline(27, 13, 18, kn[3])
    c.rect(23, 19, 29, 28, kn[4])
    c.vline(23, 19, 28, kn[5])
    c.hline(23, 29, 19, kn[5])
    c.vline(29, 19, 28, kn[2])
    c.p(26, 22, fl[4])
    c.p(25, 23, fl[5])
    c.p(27, 23, fl[3])
    c.p(26, 24, fl[3])
    c.p(26, 25, wd[3])

    return c.save("mo2k-c03-garment-rack-wood")


# ---------------------------------------------------------------------------
# 8. mo2k-c03-nightstand-oak (1x2 = 16x32, Class A)
#    Compact warm-oak 2-drawer bedside nightstand topped with
#    a warm glowing ceramic lamp and alarm clock
# ---------------------------------------------------------------------------
def gen_nightstand_oak() -> Path:
    c = Canvas(1, 2)
    oak = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    kn = R["kinari"]
    kr = R["kuro"]
    tl = R["teal"]
    sh = R["asphalt"]

    # Ground shadow
    c.rect(2, 29, 14, 30, sh[1])
    c.hline(3, 13, 31, sh[2])

    # Short oak legs (y=28..29)
    c.rect(2, 28, 3, 29, oak[4])
    c.vline(2, 28, 29, oak[5])
    c.rect(12, 28, 13, 29, oak[3])
    c.p(4, 28, wd[1])
    c.p(11, 28, wd[1])

    # Strict vertical Class A nightstand body (x=1..14, y=11..27)
    c.rect(1, 11, 14, 27, wd[2])

    # 5px horizontal warm-oak top plane (y=12..16) + 1px front lip (y=16) + eave shadow (y=17)
    c.hline(1, 14, 11, wd[3])
    c.rect(2, 12, 13, 15, oak[5])
    c.hline(2, 13, 12, oak[6])
    c.vline(2, 12, 16, oak[6])
    c.vline(13, 12, 16, oak[4])
    c.rect(3, 13, 7, 15, yl[4])     # warm pool of lamp light
    c.hline(2, 13, 16, oak[6])      # crisp 1px front lip
    c.hline(4, 7, 16, yl[5])
    c.hline(1, 14, 17, wd[1])       # eave shadow

    # 1) Warm Glowing Ceramic Bedside Lamp
    c.rect(4, 10, 6, 14, kn[4])
    c.vline(4, 10, 14, kn[5])
    c.vline(6, 10, 14, kn[2])
    c.hline(4, 6, 14, wd[3])
    c.hline(4, 6, 3, cr[6])
    c.rect(3, 4, 7, 5, yl[5])
    c.rect(2, 6, 8, 8, yl[4])
    c.vline(2, 6, 8, cr[6])
    c.vline(4, 4, 8, yl[5])
    c.vline(6, 4, 8, og[4])
    c.vline(8, 6, 8, og[3])
    c.hline(3, 7, 9, og[4])
    c.p(5, 9, yl[5])

    # 2) Compact Digital Alarm Clock
    c.rect(9, 11, 13, 14, kr[1])
    c.hline(9, 13, 11, kr[3])
    c.p(11, 10, yl[4])
    c.p(10, 12, tl[5])
    c.p(10, 13, tl[4])
    c.p(12, 12, tl[5])
    c.p(12, 13, tl[4])

    # 2 Stacked Drawers (y=18..22 and y=24..27)
    c.vline(2, 18, 27, oak[5])
    c.vline(13, 18, 27, oak[3])
    for y0, y1 in ((18, 22), (24, 27)):
        c.rect(3, y0, 12, y1, oak[4])
        c.hline(3, 12, y0, oak[5])
        c.hline(4, 6, y0 + 1, oak[5])
        c.p(7, y0 + 2, yl[5])
        c.p(8, y0 + 2, yl[3])
    c.hline(2, 13, 23, wd[1])

    return c.save("mo2k-c03-nightstand-oak")


# ---------------------------------------------------------------------------
# 9. mo2k-c03-nightstand-float (1x1 = 16x16, Class A)
#    Minimalist white cube bedside table holding smartphone on stand,
#    eyeglasses, and water glass
# ---------------------------------------------------------------------------
def gen_nightstand_float() -> Path:
    c = Canvas(1, 1)
    wh = R["white"]
    cw = R["coolwhite"]
    oak = R["cedar"]
    wd = R["wood"]
    kr = R["kuro"]
    gl = R["glass"]
    sh = R["asphalt"]

    # Ground/wall shadow
    c.rect(2, 14, 14, 15, sh[1])

    # Strict vertical Class A white cube body (x=1..14, y=2..14)
    c.rect(1, 2, 14, 14, cw[1])

    # 5px horizontal white top plane (y=2..6) + 1px front lip (y=6) + eave shadow (y=7)
    c.rect(2, 2, 13, 5, wh[5])
    c.hline(2, 13, 2, wh[6])
    c.vline(2, 2, 6, wh[6])
    c.vline(13, 2, 6, wh[4])
    c.hline(2, 13, 6, wh[6])        # crisp 1px front lip
    c.hline(2, 13, 7, cw[1])        # eave shadow

    # Crisp Micro-Props on Top (spaced cleanly so white 5px top plane breathes!)
    # 1) Left (x=3..5, y=0..3): Smartphone angled on mini charging stand
    c.rect(3, 0, 5, 3, kr[1])
    c.p(4, 1, gl[6])                # glowing lock-screen
    c.p(4, 2, gl[5])
    c.hline(3, 5, 4, cw[3])         # stand base

    # 2) Center (x=7..9, y=4): Folded eyeglasses resting cleanly on white surface
    c.p(7, 4, kr[1])
    c.p(8, 4, gl[5])
    c.p(9, 4, kr[1])

    # 3) Right (x=11..12, y=1..4): Clear water glass
    c.rect(11, 1, 12, 4, gl[5])
    c.hline(11, 12, 1, wh[6])
    c.vline(11, 2, 4, wh[6])
    c.p(12, 3, gl[4])
    c.p(12, 4, gl[3])

    # Front Face (y=8..13): Warm oak open book niche + sleek lower white drawer
    c.vline(2, 8, 13, wh[6])
    c.vline(13, 8, 13, wh[3])
    c.rect(3, 8, 12, 10, wd[2])
    c.hline(3, 12, 10, oak[4])
    c.hline(4, 8, 9, R["red"][4])
    c.p(9, 9, R["cream"][6])
    c.rect(3, 11, 12, 13, wh[5])
    c.hline(3, 12, 11, wh[6])
    c.hline(6, 9, 12, cw[2])

    return c.save("mo2k-c03-nightstand-float")


# ---------------------------------------------------------------------------
# 10. mo2k-c03-blanket-ladder (1x3 = 16x48, Class C)
#     Leaning bamboo blanket ladder draped with chunky mustard,
#     cream, and sage knit throws
# ---------------------------------------------------------------------------
def gen_blanket_ladder() -> Path:
    c = Canvas(1, 3)
    sw = R["straw"]
    oak = R["cedar"]
    wd = R["wood"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    wh = R["white"]
    md = R["midori"]
    sh = R["asphalt"]

    # Ground & wall-lean contact shadow
    c.rect(3, 44, 14, 46, sh[1])
    c.vline(13, 4, 44, sh[2])

    # Two vertical bamboo rails (x=3..4 and x=11..12, y=2..45)
    for rx, hi, mid in ((3, oak[6], sw[4]), (11, sw[5], sw[3])):
        c.vline(rx, 3, 45, hi)
        c.vline(rx + 1, 3, 45, mid)
        c.p(rx, 2, hi)
        c.p(rx + 1, 2, mid)
        for ny in (9, 18, 27, 36):
            c.p(rx, ny, sw[2])
            c.p(rx + 1, ny, wd[2])
        c.hline(rx, rx + 1, 45, wd[2])

    # Top exposed bamboo rung (y=7..8)
    c.hline(5, 10, 7, sw[5])
    c.hline(5, 10, 8, sw[2])

    # --- Blanket 1 (Upper, y=12..21): Chunky Mustard Cable-Knit Throw ---
    c.rect(6, 20, 10, 21, og[2])
    c.hline(4, 11, 12, yl[5])       # plush knit roll puffing 1px onto inner rail edge!
    c.hline(4, 11, 13, yl[4])
    c.rect(5, 14, 10, 19, yl[3])
    c.vline(5, 13, 19, yl[4])
    c.vline(10, 13, 19, og[3])
    for ky in range(14, 19, 2):
        c.p(6, ky, yl[5])
        c.p(7, ky + 1, og[3])
        c.p(8, ky, yl[4])
        c.p(9, ky + 1, og[2])
    for tx in (5, 7, 9):
        c.p(tx, 20, cr[6])

    # --- Blanket 2 (Middle, y=23..33): Soft Oatmeal-Cream Waffle Throw ---
    c.rect(6, 32, 10, 33, cr[2])
    c.hline(4, 11, 23, wh[6])
    c.hline(4, 11, 24, cr[6])
    c.rect(5, 25, 10, 31, cr[5])
    c.vline(5, 24, 31, wh[6])
    c.vline(10, 24, 31, cr[3])
    for ky in range(25, 31, 2):
        c.p(7, ky, cr[4])
        c.p(9, ky + 1, cr[3])
    c.hline(5, 10, 29, R["cha"][4])
    c.p(5, 29, R["cha"][5])
    for tx in (5, 7, 9, 10):
        c.p(tx, 32, wh[5])

    # --- Blanket 3 (Lower, y=34..43): Cozy Sage-Green Ribbed Knit Throw ---
    c.rect(6, 42, 10, 43, md[1])
    c.hline(4, 11, 34, md[6])
    c.hline(4, 11, 35, md[5])
    c.rect(5, 36, 10, 41, md[4])
    c.vline(5, 35, 41, md[5])
    c.vline(6, 36, 41, md[3])
    c.vline(7, 36, 41, md[5])
    c.vline(8, 36, 41, md[3])
    c.vline(9, 36, 41, md[4])
    c.vline(10, 35, 41, md[2])
    for tx in (5, 7, 9):
        c.p(tx, 42, md[5])

    return c.save("mo2k-c03-blanket-ladder")


def build_preview_4x(paths: list[Path]) -> Path:
    """Render a clean 4x dark-checkerboard contact sheet for visual inspection."""
    scale = 4
    pad = 16
    cols = 5
    imgs = [Image.open(p).convert("RGBA") for p in paths]
    cell_w = max(im.width for im in imgs) * scale + 24
    cell_h = max(im.height for im in imgs) * scale + 24
    rows = (len(imgs) + cols - 1) // cols
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (42, 42, 54, 255))

    for idx, im in enumerate(imgs):
        r, col = divmod(idx, cols)
        ox = pad + col * cell_w + (cell_w - im.width * scale) // 2
        oy = pad + r * cell_h + (cell_h - im.height * scale) // 2
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", up.size, (56, 56, 70, 255))
        bg_px = bg.load()
        for y in range(up.height):
            for x in range(up.width):
                if ((x // (8 * scale)) + (y // (8 * scale))) % 2 == 1:
                    bg_px[x, y] = (64, 64, 80, 255)
        bg.alpha_composite(up)
        sheet.paste(bg, (ox, oy))

    sheet.save(PREVIEW_4X_PATH)
    return PREVIEW_4X_PATH


def main() -> None:
    paths = [
        gen_wardrobe_sliding(),
        gen_wardrobe_open(),
        gen_wardrobe_glass(),
        gen_dresser_tall_5d(),
        gen_dresser_wide_6d(),
        gen_garment_rack_blk(),
        gen_garment_rack_wood(),
        gen_nightstand_oak(),
        gen_nightstand_float(),
        gen_blanket_ladder(),
    ]
    preview = build_preview_4x(paths)
    print(f"Generated {len(paths)} sprites in {PIECES_DIR} and preview {preview}")


if __name__ == "__main__":
    main()
