#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c32_interior_shops.

Generates 7 classic JRPG fantasy shop/library interior 3/4 top-down sprites (`atlas_biome_interior`):
  1. ai-ogv2-accessory-case.png   (16x32, 1x2) - Walnut & beveled glass jewelry showcase w/ rings, ruby & silver
  2. ai-ogv2-bread-shelf-pie.png  (16x32, 1x2) - Warm oak bakery pastry rack w/ lattice pie, berry tart, loaves & croissants
  3. ai-ogv2-case-scroll.png      (32x32, 2x2) - Museum beveled glass scroll case w/ unrolled rune scroll & twin rolls
  4. ai-ogv2-chained-bookcase.png (16x32, 1x2) - Forbidden grimoire dark-oak bookcase w/ diagonal iron chains & padlock
  5. ai-ogv2-display-apple.png    (16x16, 1x1) - Tilted wooden market crate brimming w/ glossy red & golden apples
  6. ai-ogv2-display-bread.png    (16x16, 1x1) - Woven wicker bakery basket w/ scored boules, baguettes & cream cloth
  7. ai-ogv2-meat-hooks.png       (32x32, 2x2) - Heavy timber & iron butcher rack w/ hams, sausages, herbs & drip trough

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (zero `#000000` pixels).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[2]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"

CLEAR = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA canvas using exclusively fable-city palette colors."""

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

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if core else R["pavement"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. ai-ogv2-accessory-case.png (16x32, 1x2)
# Elegant 3/4 top-down walnut & glass jewelry showcase cabinet
# =============================================================================
def gen_accessory_case() -> Path:
    c = Canvas(16, 32)
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    gls, nav, yel = R["glass"], R["navy"], R["yellow"]
    red, pnk, wht, cw = R["red"], R["pink"], R["white"], R["coolwhite"]
    stl, ink = R["steel"], R["ink"]

    # --- Beveled Walnut & Glass 3/4 Top Lid (x=1..14, y=3..15) ---
    c.hline(2, 13, 3, dw[0])
    c.set(1, 4, dw[0]); c.set(14, 4, dw[0])
    c.set(2, 4, yel[5])               # rear-left brass corner clasp
    c.hline(3, 9, 4, cha[5])          # sunlit rear walnut lid frame
    c.hline(10, 12, 4, cha[4])
    c.set(13, 4, yel[3])              # rear-right brass corner clasp

    # 3/4 Top Glass Lid Window & Velvet-Lined Tilted Display Tray (x=3..12, y=5..11)
    for y in range(5, 12):
        c.set(1, y, dw[0])
        c.set(2, y, cha[5] if y < 10 else cha[6])
        c.set(13, y, cha[3] if y < 10 else cha[4])
        c.set(14, y, dw[0])
        for x in range(3, 13):
            if y == 5:
                # Inner walnut rear wall + subtle glass top edge refraction
                col = gls[5] if x in (4, 5) else dw[1]
            elif x == 3 or y == 6:
                col = nav[1]          # recessed plush midnight-velvet tray bevel
            elif x == 12:
                col = nav[0]
            else:
                col = nav[2] if (x + y < 17) else nav[1]
            c.set(x, y, col)

    # Velvet cushion inner golden piping frame (x=4..11, y=6..10 corners)
    c.set(3, 11, nav[1]); c.set(12, 11, nav[0])

    # Jewelry Item 1: Delicate Twin Gold Rings on Velvet Pad (x=4..5, y=7..9)
    c.set(4, 7, wht[6])               # tiny diamond solitaire glint
    c.set(5, 7, yel[5])               # sunlit gold ring arc
    c.set(4, 8, yel[5]); c.set(5, 8, yel[3])
    c.set(5, 9, yel[4])               # second interlocking gold band

    # Jewelry Item 2: Crimson Ruby Amulet on Fine Gold Chain (x=7..9, y=6..10)
    c.set(7, 6, yel[3]); c.set(9, 6, yel[3])      # fine V-shaped gold necklace chain
    c.set(7, 7, yel[4]); c.set(9, 7, yel[2])
    c.set(8, 7, nav[0])                           # velvet hollow inside chain
    c.set(8, 8, yel[5])                           # gold bail & bezel crown
    c.set(7, 9, yel[4]); c.set(8, 9, pnk[5]); c.set(9, 9, red[4])   # gleaming ruby cabochon
    c.set(7, 10, red[3]); c.set(8, 10, red[4]); c.set(9, 10, yel[2])

    # Jewelry Item 3: Silver Moonstone Pendant on Right (x=10..11, y=6..9)
    c.set(11, 6, stl[4])
    c.set(10, 7, stl[5]); c.set(11, 7, cw[4])
    c.set(10, 8, wht[6]); c.set(11, 8, gls[5])    # silver & pale-aqua gem drop
    c.set(11, 9, stl[3])

    # Crisp Diagonal Specular Glass Lid Gleam (top-left & bottom-right)
    c.set(3, 7, gls[6]); c.set(4, 6, wht[6]); c.set(5, 5, wht[6])
    c.set(6, 5, gls[6])
    c.set(10, 11, gls[5]); c.set(11, 10, gls[6]); c.set(12, 9, gls[5])

    # Front Walnut Lid Bevel & Brass Clasp (y=12)
    c.set(1, 12, dw[0]); c.set(14, 12, dw[0])
    c.set(2, 12, yel[5])              # front-left brass corner clasp
    c.hline(3, 6, 12, cha[6])         # sunlit walnut front bevel
    c.set(7, 12, yel[5]); c.set(8, 12, yel[4])  # center brass lock clasp
    c.hline(9, 12, 12, cha[5])
    c.set(13, 12, yel[4])             # front-right brass corner clasp

    # Shallow Front Glass Vitrine Skirt Showing Velvet Cushion Edge (y=13..14)
    for y in (13, 14):
        c.set(1, y, dw[0]); c.set(14, y, dw[0])
        c.set(2, y, cha[4]); c.set(13, y, cha[2])
        for x in range(3, 13):
            if y == 13:
                col = gls[6] if x in (4, 5) else (gls[4] if x < 9 else gls[3])
            else:
                # Crimson-plum & gold cushion trim visible through lower glass front
                col = yel[4] if x in (7, 8) else (red[2] if x < 9 else red[1])
            c.set(x, y, col)

    # Overhanging Walnut Waist Molding (y=15..16)
    c.set(1, 15, dw[0]); c.set(14, 15, dw[0])
    c.hline(2, 9, 15, cha[5])
    c.hline(10, 13, 15, cha[4])
    c.hline(1, 14, 16, dw[0])         # crisp overhang shadow under showcase box

    # --- Paneled Walnut Base Pedestal (x=2..13, y=17..28) ---
    c.rect(2, 17, 13, 25, cha[3])
    c.vline(2, 17, 26, dw[0])
    c.vline(13, 17, 26, dw[0])
    c.hline(3, 12, 17, dw[2])         # upper frieze shadow

    # Sunlit left pilaster & shaded right pilaster
    c.vline(3, 17, 25, cha[5])
    c.set(3, 17, cha[6])
    c.vline(12, 17, 25, dw[3])

    # Sunken molded walnut panel frame (x=4..11, y=18..25)
    c.hline(4, 11, 18, dw[1])
    c.vline(4, 18, 25, dw[1])
    c.hline(4, 11, 25, cha[5])
    c.vline(11, 18, 25, cha[4])

    # Raised inner fielded walnut panel (x=5..10, y=19..24)
    c.rect(5, 19, 10, 24, cha[3])
    c.hline(5, 10, 19, cha[5])
    c.vline(5, 19, 24, cha[4])
    c.vline(10, 20, 24, dw[3])
    c.hline(6, 10, 24, dw[3])
    # Delicate gilded diamond inlay medallion at pedestal center
    c.set(7, 21, yel[5]); c.set(8, 21, yel[3])
    c.set(7, 22, yel[3]); c.set(8, 22, dw[2])

    # Stepped Walnut Plinth & Corner Bracket Feet (x=1..14, y=26..28)
    c.set(1, 26, dw[0]); c.set(14, 26, dw[0])
    c.hline(2, 8, 26, cha[5])
    c.hline(9, 13, 26, cha[4])

    c.set(1, 27, dw[0]); c.set(14, 27, dw[0])
    c.hline(2, 8, 27, cha[3])
    c.hline(9, 13, 27, dw[2])

    # Bracket feet left (x=1..4) & right (x=11..14) with recessed kickspace shadow
    c.hline(1, 4, 28, dw[0])
    c.hline(5, 10, 28, ink[0])
    c.hline(11, 14, 28, dw[0])

    # --- Grounded Floor Contact Shadow (y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(14, y, core=(y >= 25))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-accessory-case.png")


# =============================================================================
# 2. ai-ogv2-bread-shelf-pie.png (16x32, 1x2)
# Warm bakery 3/4 top-down oak pastry rack w/ lattice pie, berry tart & loaves
# =============================================================================
def gen_bread_shelf_pie() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    yel, org, red, pnk = R["yellow"], R["orange"], R["red"], R["pink"]
    crm, wht, cw = R["cream"], R["white"], R["coolwhite"]
    grn, ink = R["green"], R["ink"]

    # --- Top Oak Gallery Rail & Visible 3/4 Top Shelf Deck (x=1..14, y=2..12) ---
    # Corner oak post finials & low rear gallery rail (y=2..3)
    c.set(1, 2, dw[0]); c.set(2, 2, ced[5]); c.set(3, 2, dw[0])
    c.hline(4, 11, 2, dw[0])
    c.set(12, 2, dw[0]); c.set(13, 2, ced[4]); c.set(14, 2, dw[0])

    c.set(1, 3, dw[0]); c.set(2, 3, ced[6])
    c.hline(3, 9, 3, ced[4])          # warm oak rear rail
    c.hline(10, 12, 3, wood[5])
    c.set(13, 3, ced[4]); c.set(14, 3, dw[0])

    # Broad 3/4 Horizontal Top Shelf Surface (x=2..13, y=4..10)
    for y in range(4, 11):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])
        for x in range(2, 14):
            if y == 4:
                col = wood[4] if x < 9 else wood[3]   # rail contact crease
            elif y == 7:
                col = wood[5] if x < 9 else wood[4]   # plank seam
            else:
                col = ced[5] if x < 9 else ced[4]
            c.set(x, y, col)

    # Pastry 1 (Top-Left x=2..8, y=4..9): Golden Lattice-Crust Apple Pie
    c.hline(3, 8, 10, wood[2])        # pie dish contact shadow on oak shelf
    # Scalloped golden crust & ceramic pie tin base
    c.hline(3, 7, 4, org[3])
    c.set(4, 4, yel[5]); c.set(6, 4, yel[5])
    c.set(2, 5, org[3]); c.set(8, 5, org[2])
    c.set(2, 6, yel[5]); c.set(8, 6, org[3])
    c.set(2, 7, org[4]); c.set(8, 7, org[2])
    # Criss-cross golden lattice crust over warm spiced cinnamon-apple filling
    for py in range(5, 8):
        for px in range(3, 8):
            if (px + py) % 2 == 0:
                pcol = yel[5] if px < 6 else org[4]   # baked lattice strip
            else:
                pcol = red[3] if py == 6 else org[2]  # warm apple-cinnamon filling
            c.set(px, py, pcol)
    c.hline(3, 7, 8, yel[4])          # front crimped pie crust rim
    c.set(4, 8, yel[5]); c.set(5, 8, org[4])
    c.hline(3, 7, 9, cw[3])           # flared pale ceramic pie dish rim
    c.set(3, 9, wht[6]); c.set(7, 9, cw[1])

    # Pastry 2 (Top-Right x=9..13, y=4..9): Frosted Berry Tart
    c.hline(10, 13, 10, wood[2])      # tart contact shadow
    # Fluffy snow-white & pink-glazed frosting dome (y=5..7)
    c.set(10, 5, grn[4])              # tiny fresh mint leaf
    c.set(11, 4, pnk[5]); c.set(12, 4, red[4])  # glossy ruby berry crown
    c.set(11, 5, red[4]); c.set(12, 5, red[2])
    c.set(9, 6, wht[6]); c.set(10, 6, wht[6]); c.set(11, 6, crm[6]); c.set(12, 6, pnk[4]); c.set(13, 6, pnk[3])
    c.set(9, 7, crm[6]); c.set(10, 7, wht[6]); c.set(11, 7, pnk[5]); c.set(12, 7, crm[5]); c.set(13, 7, pnk[3])
    # Fluted golden shortcrust tart shell base (y=8..9)
    c.hline(9, 13, 8, org[4])
    c.set(10, 8, yel[5]); c.set(13, 8, org[2])
    c.hline(10, 12, 9, wood[5])

    # Sunlit Front Oak Lip of Top Shelf (y=11..12)
    c.set(1, 11, dw[0]); c.set(14, 11, dw[0])
    c.hline(2, 9, 11, ced[6])
    c.hline(10, 13, 11, ced[5])
    c.hline(1, 14, 12, dw[0])

    # --- Middle Shelf Depth w/ Crusty Artisan Loaves & Croissants (y=13..21) ---
    for y in range(13, 20):
        c.set(1, y, dw[0]); c.set(2, y, ced[5] if y > 13 else wood[3])
        c.set(13, y, wood[4] if y > 13 else dw[2]); c.set(14, y, dw[0])
        for x in range(3, 13):
            if y == 13:
                col = dw[1]           # deep shadow directly under top shelf
            elif y == 14:
                col = dw[2]           # rear shelf recess
            else:
                col = ced[4] if x < 8 else wood[5]  # 3/4 middle shelf floor
            c.set(x, y, col)

    # Crusty Scored Round Boule & Loaf on Left (x=3..7, y=14..19)
    c.hline(4, 6, 14, org[3])
    c.set(3, 15, org[3]); c.set(4, 15, yel[5]); c.set(5, 15, crm[6]); c.set(6, 15, org[4]); c.set(7, 15, org[2])
    c.set(3, 16, org[4]); c.set(4, 16, crm[6]); c.set(5, 16, org[4]); c.set(6, 16, yel[5]); c.set(7, 16, org[3])
    c.set(3, 17, org[3]); c.set(4, 17, org[4]); c.set(5, 17, org[3]); c.set(6, 17, org[2]); c.set(7, 17, wood[3])
    c.hline(3, 7, 18, wood[3])        # toasted bottom crust
    c.hline(4, 7, 19, wood[2])        # contact shadow on middle shelf

    # Two Golden Flaky Butter Croissants on Right (x=8..12, y=15..19)
    # Upper-left croissant (x=8..10, y=15..17)
    c.set(8, 15, yel[5]); c.set(9, 15, org[4]); c.set(10, 15, org[3])
    c.set(8, 16, org[4]); c.set(9, 16, yel[5]); c.set(10, 16, org[2])
    c.set(8, 17, org[2])
    # Front-right croissant (x=9..12, y=17..19)
    c.set(10, 17, yel[5]); c.set(11, 17, org[4]); c.set(12, 17, org[3])
    c.set(9, 18, org[4]); c.set(10, 18, crm[6]); c.set(11, 18, org[4]); c.set(12, 18, org[2])
    c.hline(9, 12, 19, wood[2])

    # Middle Shelf Front Oak Lip (y=20..21)
    c.set(1, 20, dw[0]); c.set(14, 20, dw[0])
    c.hline(2, 9, 20, ced[6])
    c.hline(10, 13, 20, ced[4])
    c.hline(1, 14, 21, dw[0])

    # --- Lower Slatted Rack Shelf w/ Flour Sack & Pastry Box + Oak Legs (y=22..28) ---
    for y in range(22, 26):
        c.set(1, y, dw[0]); c.set(2, y, ced[5])
        c.set(13, y, wood[3]); c.set(14, y, dw[0])
        for x in range(3, 13):
            c.set(x, y, dw[1] if y == 22 else (wood[4] if y == 25 else dw[2]))

    # Small tied cream flour sack on lower-left (x=4..7, y=23..25)
    c.set(5, 23, crm[6]); c.set(6, 23, red[3])      # red baker's twine tie
    c.set(4, 24, wht[6]); c.set(5, 24, crm[5]); c.set(6, 24, crm[4]); c.set(7, 24, crm[2])
    c.set(4, 25, crm[4]); c.set(5, 25, crm[4]); c.set(6, 25, crm[3]); c.set(7, 25, crm[1])

    # Warm copper/tin biscuit canister on lower-right (x=9..11, y=23..25)
    c.set(9, 23, yel[5]); c.set(10, 23, yel[4]); c.set(11, 23, org[3])
    c.set(9, 24, org[4]); c.set(10, 24, org[3]); c.set(11, 24, wood[3])
    c.set(9, 25, org[3]); c.set(10, 25, wood[4]); c.set(11, 25, dw[2])

    # Lower Shelf Rail (y=26) & Sturdy Oak Rack Legs (y=27..28)
    c.set(1, 26, dw[0]); c.set(14, 26, dw[0])
    c.hline(2, 9, 26, ced[5])
    c.hline(10, 13, 26, wood[5])

    c.hline(1, 14, 27, dw[0])
    c.set(2, 27, ced[4]); c.set(3, 27, wood[4])
    c.hline(4, 11, 27, ink[0])        # open floor shadow arch between oak legs
    c.set(12, 27, wood[3]); c.set(13, 27, wood[2])

    c.hline(1, 3, 28, dw[0])
    c.hline(4, 11, 28, ink[0])
    c.hline(12, 14, 28, dw[0])

    # --- Grounded Floor Shadow (y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(14, y, core=(y >= 25))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-bread-shelf-pie.png")


# =============================================================================
# 3. ai-ogv2-case-scroll.png (32x32, 2x2)
# Museum/library 3/4 top-down beveled glass scroll display case (2 tiles wide)
# =============================================================================
def gen_case_scroll() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    gls, yel, org = R["glass"], R["yellow"], R["orange"]
    red, mpl, nav, blu = R["red"], R["maple"], R["navy"], R["blue"]
    crm, wht, straw, ink = R["cream"], R["white"], R["straw"], R["ink"]

    # --- Wide Beveled Glass Top Hood Receding in 3/4 Depth (x=2..29, y=2..16) ---
    # Chamfered top-rear glass hood ridge (x=3..28, y=2..3)
    c.hline(4, 27, 2, dw[0])
    c.set(3, 3, dw[0]); c.set(28, 3, dw[0])
    c.set(4, 3, yel[5])               # rear-left brass hood corner joint
    c.hline(5, 16, 3, gls[6])         # pale specular rear glass bevel
    c.hline(17, 26, 3, gls[5])
    c.set(27, 3, yel[3])              # rear-right brass hood corner joint

    # Broad 3/4 Top Glass Hood Interior w/ Deep Crimson Velvet Cushion (x=2..29, y=4..13)
    for y in range(4, 14):
        c.set(2, y, dw[0])
        c.set(29, y, dw[0])
        # Beveled side glass walls receding cleanly
        c.set(3, y, gls[6] if y < 9 else gls[5])
        c.set(28, y, gls[4] if y < 9 else gls[3])
        for x in range(4, 28):
            if y == 4:
                # Inner oak tray back rim visible under glass
                col = wood[4] if x < 17 else wood[3]
            elif x in (4, 27) or y == 13:
                # Inner golden-braided cushion border inside oak tray
                col = yel[3] if (x == 4 and y < 11) else dw[2]
            elif y == 5 or x == 5:
                # Plush recessed crimson-plum velvet bevel
                col = mpl[1]
            elif x == 26 or y == 12:
                col = red[0]
            else:
                # Rich deep crimson museum velvet cushion
                col = red[1] if (x + y < 24) else mpl[2]
            c.set(x, y, col)

    # --- Display Artifact 1: Unrolled Ancient Parchment Scroll w/ Gold Ribbon Seal (x=6..19, y=5..12) ---
    # Top wooden/gilded scroll roller bar (x=6..19, y=5)
    c.set(6, 5, yel[5])               # left gilded scroll finial
    c.hline(7, 14, 5, wht[6])         # sunlit upper parchment roll cylinder
    c.hline(15, 18, 5, crm[5])
    c.set(19, 5, yel[3])              # right gilded scroll finial

    # Unrolled aged vellum sheet (x=7..18, y=6..10)
    for py in range(6, 11):
        for px in range(7, 19):
            if px == 7:
                pcol = wht[6] if py < 9 else crm[6]
            elif px == 18 or py == 10:
                pcol = crm[3]         # aged vellum right/bottom edge
            elif (px, py) in ((12, 6), (17, 8)):
                pcol = crm[4]         # subtle antique parchment mottling
            else:
                pcol = crm[6] if px < 14 else crm[5]
            c.set(px, py, pcol)

    # Illuminated crimson initial & crisp arcane rune lines on scroll
    c.set(8, 7, red[3]); c.set(9, 7, yel[4])   # gilded crimson illuminated initial
    c.set(8, 8, red[2])
    c.hline(11, 16, 7, ink[2])                 # arcane ink text line 1
    c.set(14, 7, crm[5])                       # word break
    c.hline(10, 16, 8, ink[2])                 # arcane ink text line 2
    c.set(12, 8, crm[6]); c.set(15, 8, crm[5])
    c.hline(8, 13, 9, ink[2])                  # arcane ink text line 3
    c.set(10, 9, crm[6])

    # Bottom parchment roller cylinder (x=6..19, y=11) + shadow (y=12)
    c.set(6, 11, yel[4])              # left gilded finial
    c.hline(7, 14, 11, crm[5])
    c.hline(15, 18, 11, crm[4])
    c.set(19, 11, yel[2])             # right gilded finial
    c.hline(7, 19, 12, mpl[0])        # velvet contact shadow beneath scroll

    # Gleaming Golden Ribbon & Wax/Gold Seal Draped Over Scroll Front (x=14..16, y=9..12)
    c.set(15, 9, yel[5]); c.set(16, 9, yel[4])
    c.set(14, 10, yel[4]); c.set(15, 10, wht[6]); c.set(16, 10, org[3])  # embossed gold seal
    c.set(14, 11, yel[5]); c.set(16, 11, yel[3])                         # forked golden ribbon tails
    c.set(14, 12, yel[3]); c.set(16, 12, org[2])

    # --- Display Artifact 2: Two Rolled Scrolls Beside It on Right (x=21..26, y=5..12) ---
    # Rolled Scroll A (x=21..23, y=5..11) bound w/ royal-sapphire silk band
    c.set(21, 5, crm[5]); c.set(22, 5, wht[6]); c.set(23, 5, crm[3])
    for sy in range(6, 11):
        c.set(21, sy, wht[6] if sy < 9 else crm[5])
        c.set(22, sy, crm[5] if sy < 9 else crm[4])
        c.set(23, sy, crm[2])
    c.set(21, 8, blu[5]); c.set(22, 8, nav[4]); c.set(23, 8, nav[2])     # sapphire silk tie
    c.set(21, 11, crm[3]); c.set(22, 11, ink[1]); c.set(23, 11, mpl[0])  # spiral rolled end

    # Rolled Scroll B (x=24..26, y=6..12) bound w/ crimson-gold cord
    c.set(24, 6, crm[5]); c.set(25, 6, crm[4]); c.set(26, 6, straw[2])
    for sy in range(7, 12):
        c.set(24, sy, crm[5])
        c.set(25, sy, straw[4])
        c.set(26, sy, straw[2])
    c.set(24, 9, yel[5]); c.set(25, 9, red[4]); c.set(26, 9, red[2])     # gold & crimson band
    c.set(24, 12, straw[3]); c.set(25, 12, ink[1]); c.set(26, 12, mpl[0])

    # --- Pale Specular Highlights Across Beveled 3/4 Glass Top Hood ---
    # Top-left diagonal specular reflection streak on glass hood
    for gx, gy, gcol in (
        (4, 7, wht[6]), (5, 6, wht[6]), (6, 5, gls[6]),
        (4, 9, gls[6]), (5, 8, gls[6]),
        (19, 4, wht[6]), (20, 4, gls[6]),
        (25, 13, gls[6]), (26, 12, wht[6]), (27, 11, gls[6]),
    ):
        c.set(gx, gy, gcol)

    # Front-top horizontal glass bevel ridge & shallow front vitrine pane (y=13..14)
    c.hline(4, 12, 13, wht[6])        # gleaming front-top bevel edge of glass hood
    c.hline(13, 21, 13, gls[6])
    c.hline(22, 27, 13, gls[5])

    c.set(2, 14, dw[0]); c.set(29, 14, dw[0])
    c.set(3, 14, gls[5]); c.set(28, 14, gls[3])
    for x in range(4, 28):
        # Shallow vertical front glass face revealing crimson velvet base rim
        if x in (5, 6, 18):
            c.set(x, 14, gls[6])
        else:
            c.set(x, 14, gls[4] if x < 16 else gls[3])

    # Carved Oak & Brass Showcase Waist Molding (y=15..16)
    c.set(2, 15, dw[0]); c.set(29, 15, dw[0])
    c.hline(3, 4, 15, yel[5])         # front-left brass corner bracket
    c.hline(5, 18, 15, ced[6])        # sunlit carved oak molding
    c.hline(19, 26, 15, ced[5])
    c.hline(27, 28, 15, yel[4])       # front-right brass corner bracket
    c.hline(2, 29, 16, dw[0])         # crisp overhang shadow

    # --- Carved Oak Museum Cabinet Base (x=3..28, y=17..29) ---
    c.rect(3, 17, 28, 26, wood[3])
    c.vline(3, 17, 28, dw[0])
    c.vline(28, 17, 28, dw[0])
    c.hline(4, 27, 17, dw[2])

    # Three vertical carved oak pilasters: left (x=4..5), center (x=15..16), right (x=26..27)
    for px, hi, lo in ((4, ced[4], wood[4]), (15, wood[5], wood[3]), (26, wood[4], wood[2])):
        c.vline(px, 17, 26, hi)
        c.vline(px + 1, 17, 26, lo)
        c.set(px, 17, yel[4])         # small brass capital stud

    # Twin sunken molded oak doors/panels: Left (x=6..14) & Right (x=17..25), y=18..25
    for px0, px1 in ((6, 14), (17, 25)):
        c.hline(px0, px1, 18, dw[1])
        c.vline(px0, 18, 25, dw[1])
        c.hline(px0, px1, 25, ced[4])
        c.vline(px1, 18, 25, wood[5])

        c.rect(px0 + 1, 19, px1 - 1, 24, wood[4])
        c.hline(px0 + 1, px1 - 1, 19, ced[4])
        c.vline(px0 + 1, 19, 24, wood[5])
        c.vline(px1 - 1, 20, 24, wood[3])
        c.hline(px0 + 2, px1 - 1, 24, wood[3])

        # Carved gilded rosette medallion in each panel center
        mx = (px0 + px1) // 2
        c.set(mx, 21, yel[5]); c.set(mx + 1, 21, yel[3])
        c.set(mx, 22, wood[5]); c.set(mx + 1, 22, dw[2])

    # Brass cabinet door knobs flanking center pilaster
    c.set(13, 22, yel[5])
    c.set(18, 22, yel[4])

    # Stepped Carved Oak Plinth & Bracket Feet (x=2..29, y=26..29)
    c.set(2, 26, dw[0]); c.set(29, 26, dw[0])
    c.hline(3, 18, 26, ced[5])
    c.hline(19, 28, 26, wood[5])

    c.set(2, 27, dw[0]); c.set(29, 27, dw[0])
    c.hline(3, 18, 27, wood[3])
    c.hline(19, 28, 27, wood[2])

    c.hline(2, 29, 28, dw[0])
    c.set(3, 28, wood[4]); c.set(4, 28, wood[3]); c.set(5, 28, wood[2])
    c.hline(7, 24, 28, dw[0])
    c.set(26, 28, wood[3]); c.set(27, 28, wood[2]); c.set(28, 28, dw[2])

    # Sturdy corner feet (x=2..6 & x=25..29) w/ recessed kickspace shadow at y=29
    c.hline(2, 6, 29, dw[0])
    c.hline(7, 24, 29, ink[0])
    c.hline(25, 29, 29, dw[0])

    # --- Grounded Floor Shadow (y=29..31 + right cast x=29..30) ---
    for y in range(29, 32):
        for x in range(3, 30):
            if y == 31 and (x < 5 or x > 28):
                continue
            c.shadow(x, y, core=(y <= 30 and 4 <= x <= 27))
    for y in range(18, 30):
        c.shadow(29, y, core=(y >= 24))
        if y >= 25:
            c.shadow(30, y, core=False)

    return c.save("ai-ogv2-case-scroll.png")


# =============================================================================
# 4. ai-ogv2-chained-bookcase.png (16x32, 1x2)
# Restricted-library 3/4 forbidden grimoire bookcase w/ diagonal iron chains
# =============================================================================
def gen_chained_bookcase() -> Path:
    c = Canvas(16, 32)
    dw, wood, cha = R["darkwood"], R["wood"], R["cha"]
    kuro, stl, cw, wht = R["kuro"], R["steel"], R["coolwhite"], R["white"]
    red, nav, grn, mid = R["red"], R["navy"], R["green"], R["midori"]
    yel, org, rft, ink = R["yellow"], R["orange"], R["rooftile"], R["ink"]

    # --- Visible Beveled Dark-Oak Cornice Top in 3/4 View (x=1..14, y=1..7) ---
    c.hline(2, 13, 1, dw[0])
    c.set(2, 1, kuro[2]); c.set(13, 1, kuro[1])  # iron corner finials

    for y in range(2, 6):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])
        for x in range(2, 14):
            if x in (2, 13) and y == 2:
                col = stl[4] if x == 2 else kuro[4]  # wrought-iron rear corner straps
            elif y == 2:
                col = cha[5] if x < 10 else cha[4]   # sunlit rear cornice rim
            elif y == 3:
                col = dw[2] if 3 < x < 12 else cha[3]  # recessed 3/4 coffer groove
            elif y == 4:
                col = cha[4] if x < 9 else cha[3]
            else:
                col = cha[5] if x < 10 else cha[4]   # front-top catch-light before cornice lip
            c.set(x, y, col)

    # Overhanging Beveled Dark-Oak Cornice Molding (y=6..7)
    c.set(1, 6, dw[0]); c.set(14, 6, dw[0])
    c.set(2, 6, stl[5])               # iron left cornice clasp
    c.hline(3, 9, 6, cha[5])
    c.hline(10, 12, 6, cha[4])
    c.set(13, 6, kuro[4])             # iron right cornice clasp
    c.hline(1, 14, 7, dw[0])          # deep cornice overhang shadow

    # --- Dark-Oak Side Uprights & 3 Deep Shelves (x=1..14, y=8..25) ---
    for y in range(8, 26):
        c.set(1, y, dw[0])
        c.set(2, y, cha[4] if y < 18 else cha[3])
        c.set(13, y, dw[3] if y < 18 else dw[2])
        c.set(14, y, dw[0])

    # Deep dark interior recess behind shelves (x=3..12, y=8..24)
    c.rect(3, 8, 12, 24, ink[0])

    # Helper to paint packed leather-bound arcane tomes on a shelf
    def draw_tomes(y_base: int, specs: list[tuple[int, int, int, list[tuple[int, int, int, int]], int]]) -> None:
        """specs: (x0, width, height, ramp_pair [hi, sh], gold_band_offset)"""
        for x0, bw, bh, cols, g_off in specs:
            y_top = y_base - bh + 1
            for bx in range(x0, x0 + bw):
                col = cols[0] if bx == x0 else cols[1]
                for by in range(y_top, y_base + 1):
                    if by == y_top:
                        # Top page/headband edge in 3/4 view
                        c.set(bx, by, R["cream"][3] if bx == x0 else cols[0])
                    elif by == y_top + g_off or by == y_base - 1:
                        c.set(bx, by, yel[3] if bx == x0 else yel[2])
                    else:
                        c.set(bx, by, col)

    # Shelf 1 Tomes (y=8..12, resting on shelf plank y=13)
    draw_tomes(12, [
        (3, 2, 4, [red[2], red[1]], 1),       # crimson folio
        (5, 2, 5, [nav[3], nav[2]], 2),       # tall midnight-navy grimoire
        (7, 2, 4, [grn[2], grn[1]], 1),       # emerald herbal codex
        (9, 2, 5, [rft[2], rft[1]], 2),       # plum-burgundy tome
        (11, 2, 4, [cha[4], cha[2]], 1),      # aged leather volume
    ])
    c.hline(2, 13, 13, cha[4])
    c.hline(9, 13, 13, cha[3])

    # Shelf 2 Tomes (y=14..18, resting on shelf plank y=19)
    draw_tomes(18, [
        (3, 2, 5, [mid[3], mid[1]], 2),       # dark-jade tome
        (5, 2, 4, [red[3], red[1]], 1),       # ruby-bound codex
        (7, 2, 4, [nav[2], nav[1]], 1),       # deep navy tome behind padlock
        (9, 2, 5, [cha[3], dw[3]], 2),        # dark walnut grimoire
        (11, 2, 4, [red[2], red[0]], 1),      # crimson tome
    ])
    c.hline(2, 13, 19, cha[4])
    c.hline(9, 13, 19, cha[3])

    # Shelf 3 Tomes (y=20..24, resting on base plinth y=25)
    draw_tomes(24, [
        (3, 2, 4, [nav[3], nav[1]], 1),       # sapphire-navy volume
        (5, 2, 5, [cha[4], cha[2]], 2),       # heavy calfskin ledger
        (7, 2, 4, [red[2], red[1]], 1),       # blood-red grimoire
        (9, 2, 4, [grn[2], grn[1]], 1),       # forest-emerald volume
        (11, 2, 5, [rft[2], rft[0]], 2),      # plum forbidden tome
    ])

    # --- Crisp Diagonal Forged-Iron Chains & Central Brass Padlock ---
    # Heavy wrought-iron anchor staples on oak side stiles
    for ax, ay in ((2, 10), (13, 10), (2, 22), (13, 22)):
        c.set(ax, ay, stl[5] if ax == 2 else stl[4])
        c.set(ax, ay + 1, kuro[1])

    # Diagonal X-draped iron chain links w/ 1px dark iron separation shadow below each link
    chain_links = [
        # Upper-left to center
        (3, 11, stl[6]), (4, 12, cw[3]), (5, 13, stl[6]), (6, 14, stl[4]),
        # Upper-right to center
        (12, 11, stl[5]), (11, 12, stl[4]), (10, 13, stl[6]), (9, 14, stl[4]),
        # Center to lower-left
        (6, 18, stl[5]), (5, 19, stl[6]), (4, 20, cw[3]), (3, 21, stl[5]),
        # Center to lower-right
        (9, 18, stl[4]), (10, 19, stl[5]), (11, 20, stl[4]), (12, 21, stl[5]),
    ]
    for lx, ly, _ in chain_links:
        c.set(lx, ly + 1, kuro[0])            # crisp dark-iron shadow cushion
        if ly > 9:
            c.set(lx, ly - 1, kuro[0])
    for lx, ly, lcol in chain_links:
        c.set(lx, ly, lcol)                   # gleaming forged-iron chain link

    # Central Padlock Dark Backing Ring + Steel Shackle + Gleaming Brass Body (x=6..9, y=14..19)
    c.rect(5, 15, 10, 19, kuro[0])
    # Hardened steel shackle loop (x=7..8, y=14..15)
    c.set(7, 14, stl[6]); c.set(8, 14, stl[4])
    c.set(6, 15, kuro[0]); c.set(7, 15, stl[5]); c.set(8, 15, stl[3]); c.set(9, 15, kuro[0])
    # Solid polished brass padlock body (x=6..9, y=16..18)
    c.set(6, 16, yel[5]); c.set(7, 16, wht[6]); c.set(8, 16, yel[4]); c.set(9, 16, yel[2])
    c.set(6, 17, yel[4]); c.set(7, 17, dw[0]);  c.set(8, 17, yel[4]); c.set(9, 17, org[2])
    c.set(6, 18, yel[3]); c.set(7, 18, dw[0]);  c.set(8, 18, yel[2]); c.set(9, 18, yel[1])

    # --- Sturdy Dark-Oak Plinth & Bracket Feet (x=1..14, y=25..28) ---
    c.set(1, 25, dw[0]); c.set(14, 25, dw[0])
    c.hline(2, 9, 25, cha[5])
    c.hline(10, 13, 25, cha[4])

    c.set(1, 26, dw[0]); c.set(14, 26, dw[0])
    c.hline(2, 8, 26, cha[3])
    c.hline(9, 13, 26, dw[2])

    c.hline(1, 14, 27, dw[0])
    c.set(2, 27, cha[3]); c.set(3, 27, dw[3])
    c.hline(5, 10, 27, ink[0])
    c.set(12, 27, dw[2])

    c.hline(1, 4, 28, dw[0])
    c.hline(5, 10, 28, ink[0])
    c.hline(11, 14, 28, dw[0])

    # --- Grounded Floor Shadow (y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(20, 29):
        c.shadow(14, y, core=(y >= 24))
        if y >= 25:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-chained-bookcase.png")


# =============================================================================
# 5. ai-ogv2-display-apple.png (16x16, 1x1)
# Crisp 3/4 tilted wooden market crate brimming w/ glossy red & golden apples
# =============================================================================
def gen_display_apple() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    red, mpl, pnk = R["red"], R["maple"], R["pink"]
    yel, org, wht = R["yellow"], R["orange"], R["white"]
    fol, grn = R["foliage"], R["green"]

    # --- 3/4 Tilted Wooden Market Crate Frame (x=1..14, y=2..13) ---
    # Rear elevated wood rim contour behind fruit mound (y=2..3)
    c.hline(3, 12, 2, dw[0])
    c.set(2, 3, dw[0]); c.set(13, 3, dw[0])

    # Tilted side crate boards (x=1..2 and x=13..14, y=4..12)
    for y in range(4, 13):
        c.set(1, y, dw[0])
        c.set(2, y, ced[5] if y < 10 else ced[6])   # sunlit left bevel
        c.set(13, y, wood[4] if y < 10 else wood[3])
        c.set(14, y, dw[0])

    # Dark apple-bed interior recess before painting plump apples (x=3..12, y=3..9)
    c.rect(3, 3, 12, 9, mpl[0])

    # --- Brimming Mound of Glossy Red & Golden Apples + Leaves (x=3..12, y=1..9) ---
    # Back-Center Golden Honeycrisp Apple (x=6..9, y=2..5)
    c.set(7, 1, dw[1])                # tiny apple stem
    c.set(6, 2, org[3]); c.set(7, 2, yel[5]); c.set(8, 2, yel[4]); c.set(9, 2, org[3])
    c.set(6, 3, yel[5]); c.set(7, 3, wht[6]); c.set(8, 3, yel[5]); c.set(9, 3, org[4])
    c.set(6, 4, yel[4]); c.set(7, 4, yel[4]); c.set(8, 4, org[4]); c.set(9, 4, org[2])

    # Back-Left Crimson Apple (x=3..5, y=3..5)
    c.set(3, 3, red[3]); c.set(4, 3, pnk[5]); c.set(5, 3, red[4])
    c.set(3, 4, red[4]); c.set(4, 4, red[4]); c.set(5, 4, red[2])
    c.set(3, 5, red[2]); c.set(4, 5, mpl[2]); c.set(5, 5, mpl[1])

    # Back-Right Ruby Apple (x=10..12, y=3..5)
    c.set(10, 3, red[4]); c.set(11, 3, pnk[5]); c.set(12, 3, red[3])
    c.set(10, 4, red[3]); c.set(11, 4, red[4]); c.set(12, 4, red[2])
    c.set(10, 5, mpl[2]); c.set(11, 5, red[2]); c.set(12, 5, mpl[1])

    # Crisp Fresh Green Orchard Leaves Tucked Between Apples
    c.set(5, 2, fol[6]); c.set(6, 2, grn[4])     # top-left leaf pair
    c.set(9, 5, fol[6]); c.set(10, 5, fol[4])    # right-middle leaf
    c.set(3, 6, grn[4])                          # left edge leaf tip

    # Front-Left Golden-Amber Apple (x=3..5, y=6..9)
    c.set(3, 7, yel[5]); c.set(4, 6, yel[5]); c.set(5, 6, org[4])
    c.set(4, 7, wht[6]); c.set(5, 7, yel[4])
    c.set(3, 8, yel[4]); c.set(4, 8, org[4]); c.set(5, 8, org[2])
    c.set(3, 9, org[3]); c.set(4, 9, org[2]); c.set(5, 9, mpl[1])

    # Front-Center Glossy Crimson Apple (x=6..9, y=5..9)
    c.set(7, 5, dw[1])                # stem dimple
    c.set(6, 6, red[4]); c.set(7, 6, red[3]); c.set(8, 6, red[4]); c.set(9, 6, red[2])
    c.set(6, 7, pnk[5]); c.set(7, 7, wht[6]); c.set(8, 7, red[4]); c.set(9, 7, red[3])
    c.set(6, 8, red[4]); c.set(7, 8, red[3]); c.set(8, 8, red[2]); c.set(9, 8, mpl[2])
    c.set(6, 9, red[2]); c.set(7, 9, red[2]); c.set(8, 9, mpl[1]); c.set(9, 9, mpl[0])

    # Front-Right Red-Gold Blush Apple (x=10..12, y=6..9)
    c.set(10, 6, org[4]); c.set(11, 6, red[4]); c.set(12, 6, red[2])
    c.set(10, 7, pnk[5]); c.set(11, 7, red[4]); c.set(12, 7, red[3])
    c.set(10, 8, red[3]); c.set(11, 8, red[2]); c.set(12, 8, mpl[2])
    c.set(10, 9, mpl[2]); c.set(11, 9, mpl[1]); c.set(12, 9, mpl[0])

    # --- Warm Beveled Front Wooden Crate Slat & Corner Nails (y=10..13) ---
    c.hline(2, 9, 10, ced[6])         # sunlit front crate lip bevel
    c.hline(10, 13, 10, ced[5])

    c.hline(2, 9, 11, ced[4])
    c.hline(10, 13, 11, wood[5])
    c.set(3, 11, dw[2]); c.set(12, 11, dw[2])  # iron crate corner brads

    c.hline(2, 8, 12, wood[4])
    c.hline(9, 13, 12, wood[3])

    c.hline(1, 14, 13, dw[0])         # warm umber bottom crate edge (zero #000000)

    # --- Grounded Contact Shadow (y=14..15 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 14, core=(3 <= x <= 13))
    for x in range(3, 13):
        c.shadow(x, 15, core=False)
    for y in range(10, 14):
        c.shadow(14, y, core=(y >= 12))
        if y >= 12:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-display-apple.png")


# =============================================================================
# 6. ai-ogv2-display-bread.png (16x16, 1x1)
# Matching 3/4 woven wicker bakery basket w/ boules, baguettes & cream cloth
# =============================================================================
def gen_display_bread() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    straw, crm, wht = R["straw"], R["cream"], R["white"]
    yel, org, red = R["yellow"], R["orange"], R["red"]

    # --- 3/4 Woven Wicker Basket Base & Braided Rim (x=1..14, y=3..13) ---
    c.hline(3, 8, 3, dw[0])           # rear wicker rim behind left boule
    for y in range(4, 13):
        c.set(1, y if y >= 5 else 5, dw[0])
        c.set(14, y if y >= 5 else 5, dw[0])

    # Dark toasted interior shadow bed inside basket (x=2..13, y=4..9)
    c.rect(2, 4, 13, 9, wood[1])

    # --- Diagonal Scored Baguettes Jutting on Back-Right (x=8..14, y=1..8) ---
    # Baguette 1 (upper-middle diagonal x=7..12, y=1..6)
    c.hline(9, 11, 1, wood[2])        # warm toasted baguette outline
    c.set(8, 2, wood[2]); c.set(9, 2, yel[5]); c.set(10, 2, wht[6]); c.set(11, 2, org[4]); c.set(12, 2, wood[2])
    c.set(7, 3, org[3]);  c.set(8, 3, wht[6]); c.set(9, 3, org[4]);  c.set(10, 3, org[3]); c.set(11, 3, wood[3])
    c.set(7, 4, yel[5]);  c.set(8, 4, org[4]); c.set(9, 4, org[3]);  c.set(10, 4, wood[2])
    c.set(7, 5, org[3]);  c.set(8, 5, org[2])

    # Baguette 2 (right diagonal x=10..14, y=2..7)
    c.set(12, 2, wood[2]); c.set(13, 2, wood[2])
    c.set(11, 3, org[4]); c.set(12, 3, yel[5]); c.set(13, 3, wht[6]); c.set(14, 3, wood[2])
    c.set(10, 4, org[4]); c.set(11, 4, wht[6]); c.set(12, 4, org[4]); c.set(13, 4, org[3]); c.set(14, 4, dw[0])
    c.set(9, 5, yel[5]);  c.set(10, 5, org[4]); c.set(11, 5, org[3]); c.set(12, 5, org[2]); c.set(13, 5, wood[3])
    c.set(9, 6, org[3]);  c.set(10, 6, org[2]); c.set(11, 6, wood[2])

    # --- Plump Golden-Crusted Round Artisan Boule on Left (x=2..8, y=4..9) ---
    c.hline(3, 6, 4, org[3])
    c.set(2, 5, org[3]); c.set(3, 5, yel[5]); c.set(4, 5, wht[6]); c.set(5, 5, yel[5]); c.set(6, 5, org[4]); c.set(7, 5, org[2])
    c.set(2, 6, org[4]); c.set(3, 6, crm[6]); c.set(4, 6, org[4]); c.set(5, 6, wht[6]); c.set(6, 6, org[4]); c.set(7, 6, org[3]); c.set(8, 6, wood[2])
    c.set(2, 7, org[3]); c.set(3, 7, yel[5]); c.set(4, 7, org[4]); c.set(5, 7, org[3]); c.set(6, 7, org[3]); c.set(7, 7, org[2]); c.set(8, 7, wood[1])
    c.set(3, 8, org[2]); c.set(4, 8, org[3]); c.set(5, 8, org[2]); c.set(6, 8, wood[3]); c.set(7, 8, wood[2])

    # --- Glossy Golden Brioche Roll on Front-Right (x=9..13, y=6..9) ---
    c.set(10, 6, yel[5]); c.set(11, 6, org[4]); c.set(12, 6, org[3])
    c.set(9, 7, org[4]);  c.set(10, 7, wht[6]); c.set(11, 7, yel[5]); c.set(12, 7, org[4]); c.set(13, 7, org[2])
    c.set(9, 8, org[3]);  c.set(10, 8, org[4]); c.set(11, 8, org[3]); c.set(12, 8, org[2]); c.set(13, 8, wood[3])

    # --- Folded Cream Bakery Cloth Napkin & Braided Wicker Front (y=8..13) ---
    # Braided golden rattan rim across y=9
    for x in range(2, 14):
        c.set(x, 9, straw[5] if x % 2 == 0 else ced[5])

    # Woven wicker front wall (y=10..12) w/ alternating over-under rattan weave
    for y in range(10, 13):
        for x in range(2, 14):
            if y == 12:
                wcol = wood[4] if (x + y) % 2 == 0 else wood[3]
            else:
                wcol = ced[5] if (x + y) % 2 == 0 else wood[4]
            c.set(x, y, wcol)

    # Crisp folded cream linen cloth draping over front-left rim (x=2..7, y=8..11) + right corner peek
    c.set(2, 8, crm[6]); c.set(3, 8, wht[6]); c.set(12, 8, crm[6]); c.set(13, 8, crm[4])
    c.set(2, 9, wht[6]); c.set(3, 9, wht[6]); c.set(4, 9, crm[6]); c.set(5, 9, crm[5]); c.set(6, 9, crm[3])
    c.set(3, 10, wht[6]); c.set(4, 10, red[3]); c.set(5, 10, crm[5]); c.set(6, 10, wood[2])  # red baker's stitch
    c.set(4, 11, crm[5]); c.set(5, 11, wood[2])

    # Tapered bottom wicker edge (y=12 corners & y=13 base)
    c.set(1, 12, CLEAR); c.set(14, 12, CLEAR)
    c.set(2, 12, dw[0]); c.set(13, 12, dw[0])
    c.hline(2, 13, 13, dw[0])

    # --- Grounded Contact Shadow (y=14..15 + right cast x=14..15) ---
    for x in range(2, 14):
        c.shadow(x, 14, core=(3 <= x <= 12))
    for x in range(3, 13):
        c.shadow(x, 15, core=False)
    for y in range(10, 14):
        c.shadow(14, y, core=(y >= 12))
        if y == 13:
            c.shadow(15, y, core=False)

    return c.save("ai-ogv2-display-bread.png")


# =============================================================================
# 7. ai-ogv2-meat-hooks.png (32x32, 2x2)
# Butcher/cellar 3/4 heavy timber & iron hanging rack w/ hams, sausages & herbs
# =============================================================================
def gen_meat_hooks() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kuro, stl, wht = R["kuro"], R["steel"], R["white"]
    red, mpl, pnk, aka, org = R["red"], R["maple"], R["pink"], R["aka"], R["orange"]
    crm, kin, straw = R["cream"], R["kinari"], R["straw"]
    fol, mid, moss, ink = R["foliage"], R["midori"], R["moss"], R["ink"]

    # --- 3/4 Heavy Timber A-Frame Uprights (Rear + Front Legs) & Crossbeam ---
    # Rear A-frame legs receding higher/inward (x=4..5 & x=26..27, y=2..23)
    for y in range(2, 24):
        c.set(4, y, dw[0]); c.set(5, y, wood[3]); c.set(6, y, dw[1])
        c.set(25, y, dw[1]); c.set(26, y, wood[2]); c.set(27, y, dw[0])

    # Heavy Timber 3/4 Top Crossbeam (x=1..30, y=2..7)
    # Visible sunlit top horizontal face (y=3..4) + front face (y=5) + iron hook bar (y=6)
    c.hline(2, 29, 2, dw[0])
    c.set(1, 3, dw[0]); c.set(30, 3, dw[0])
    c.hline(2, 20, 3, ced[6])         # sunlit 3/4 top beam plane
    c.hline(21, 29, 3, ced[5])

    c.set(1, 4, dw[0]); c.set(30, 4, dw[0])
    c.hline(2, 19, 4, ced[5])
    c.hline(20, 29, 4, wood[6])

    c.set(1, 5, dw[0]); c.set(30, 5, dw[0])
    c.hline(2, 18, 5, wood[5])        # front vertical face of crossbeam
    c.hline(19, 29, 5, wood[4])

    # Bolted forged-iron flat bar along lower crossbeam face (x=2..29, y=6..7)
    c.set(1, 6, kuro[0]); c.set(30, 6, kuro[0])
    c.hline(2, 29, 6, kuro[3])
    for bx in (3, 7, 15, 21, 28):
        c.set(bx, 6, stl[5])          # gleaming iron bolt heads
    c.hline(2, 29, 7, kuro[0])

    # Front A-frame timber uprights stepping forward/outward (x=2..4 & x=27..29, y=5..29)
    # Left front post w/ 3/4 top bevel cap at y=4..5
    c.hline(2, 4, 4, dw[0])
    c.set(2, 5, dw[0]); c.set(3, 5, ced[6]); c.set(4, 5, ced[5])
    for y in range(6, 29):
        c.set(2, y, dw[0])
        c.set(3, y, ced[5] if y < 20 else ced[4])
        c.set(4, y, wood[4] if y < 20 else wood[3])
        c.set(5, y, dw[0])
    # Iron gusset strap on left post
    c.hline(2, 5, 7, kuro[3]); c.set(3, 7, stl[5])

    # Right front post w/ 3/4 top bevel cap at y=4..5
    c.hline(27, 29, 4, dw[0])
    c.set(27, 5, ced[5]); c.set(28, 5, ced[4]); c.set(29, 5, dw[0])
    for y in range(6, 29):
        c.set(26, y, dw[0])
        c.set(27, y, wood[5] if y < 18 else wood[4])
        c.set(28, y, wood[3] if y < 18 else wood[2])
        c.set(29, y, dw[0])
    c.hline(26, 29, 7, kuro[2]); c.set(27, 7, stl[4])

    # --- Forged-Iron S-Hooks Looping Over Rail (x=9, 14, 19, 23) ---
    for hx in (9, 14, 19, 23):
        c.set(hx, 5, stl[6])
        c.set(hx, 6, stl[5]); c.set(hx + 1, 6, kuro[0])
        c.set(hx, 7, stl[4]); c.set(hx - 1, 8, stl[6]); c.set(hx, 8, kuro[1])
        c.set(hx - 1, 9, stl[5])

    # --- Hanging Item 1 (x=6..11, y=8..19): Large Cured Boar Ham Haunch ---
    # Pale bone hock & butcher's twine loop at top (x=8..9, y=8..10)
    c.set(8, 9, wht[6]); c.set(9, 9, crm[4])
    c.set(8, 10, straw[5]); c.set(9, 10, straw[3])  # tied twine collar
    # Plump pear-shaped cured ham haunch w/ creamy fat collar & smoked ruby meat
    c.hline(7, 10, 11, dw[0])
    c.set(8, 11, crm[6]); c.set(9, 11, kin[4])      # pale fat rind collar
    for hy, row in enumerate([
        # x=6..11 for y=12..19
        [dw[0],  crm[6], kin[4], pnk[4], red[3], dw[0]],   # y=12 fat-to-meat transition
        [dw[0],  pnk[5], red[4], red[3], red[2], dw[0]],   # y=13 glossy cured ham shoulder
        [dw[0],  red[4], pnk[4], red[3], mpl[2], dw[0]],   # y=14
        [dw[0],  red[4], red[3], red[2], mpl[2], dw[0]],   # y=15 widest belly
        [dw[0],  red[3], red[3], mpl[2], mpl[1], dw[0]],   # y=16
        [dw[0],  red[2], mpl[2], mpl[1], red[0], dw[0]],   # y=17 smoked base
        [CLEAR,  dw[0],  mpl[2], mpl[1], dw[0],  CLEAR],   # y=18 rounded bottom
        [CLEAR,  CLEAR,  dw[0],  dw[0],  CLEAR,  CLEAR],   # y=19 contour
    ], start=12):
        for dx, col in enumerate(row):
            if col != CLEAR:
                c.set(6 + dx, hy, col)

    # --- Hanging Item 2 (x=12..16, y=9..17): Spiced Prosciutto / Second Ham Haunch ---
    c.set(13, 9, wht[6]); c.set(14, 9, crm[4])      # bone tip
    c.set(13, 10, straw[4]); c.set(14, 10, wood[4]) # twine tie
    for hy, row in enumerate([
        # x=12..16 for y=11..17
        [dw[0],  crm[6], kin[3], aka[4], dw[0]],    # y=11 creamy rind
        [dw[0],  aka[5], red[4], aka[3], dw[0]],    # y=12 spiced mahogany-red cut
        [dw[0],  pnk[4], aka[4], mpl[2], dw[0]],    # y=13 highlight
        [dw[0],  aka[4], red[3], mpl[2], dw[0]],    # y=14
        [dw[0],  aka[3], mpl[2], mpl[1], dw[0]],    # y=15
        [CLEAR,  dw[0],  mpl[2], dw[0],  CLEAR],    # y=16 tapered base
        [CLEAR,  CLEAR,  dw[0],  CLEAR,  CLEAR],    # y=17
    ], start=11):
        for dx, col in enumerate(row):
            if col != CLEAR:
                c.set(12 + dx, hy, col)

    # --- Hanging Item 3 (x=17..21, y=9..20): Draped Smoked Sausage Links ---
    # Twin festoon of 3 plump curved smoked sausages pinched w/ pale butcher's twine!
    c.set(18, 9, crm[5]); c.set(19, 9, straw[4])    # top twine knot on hook
    # Link 1 (left-upper x=17..19, y=10..13) & right strand (x=19..21, y=10..13)
    sausage_px = [
        (17, 10, dw[0]), (18, 10, org[4]), (19, 10, aka[3]), (20, 10, aka[4]), (21, 10, dw[0]),
        (17, 11, aka[5]), (18, 11, pnk[4]), (19, 11, dw[0]), (20, 11, org[4]), (21, 11, aka[2]),
        (17, 12, aka[4]), (18, 12, red[3]), (19, 12, dw[0]), (20, 12, aka[3]), (21, 12, mpl[1]),
        # Pinched twine twist between links at y=13
        (17, 13, dw[0]), (18, 13, crm[6]), (19, 13, dw[0]), (20, 13, crm[5]), (21, 13, dw[0]),
        # Link 2 (y=14..16)
        (17, 14, aka[4]), (18, 14, org[4]), (19, 14, dw[0]), (20, 14, aka[4]), (21, 14, aka[2]),
        (17, 15, red[3]), (18, 15, aka[3]), (19, 15, dw[0]), (20, 15, red[3]), (21, 15, mpl[2]),
        # Pinched twine twist at y=16
        (17, 16, dw[0]), (18, 16, crm[5]), (19, 16, dw[0]), (20, 16, crm[4]), (21, 16, dw[0]),
        # Bottom curved link loop (x=17..21, y=17..20)
        (17, 17, dw[0]), (18, 17, org[4]), (19, 17, dw[0]), (20, 17, aka[4]), (21, 17, dw[0]),
        (17, 18, dw[0]), (18, 18, aka[4]), (19, 18, aka[4]), (20, 18, red[2]), (21, 18, dw[0]),
        (18, 19, dw[0]), (19, 19, mpl[2]), (20, 19, dw[0]),
    ]
    for sx, sy, scol in sausage_px:
        c.set(sx, sy, scol)

    # --- Hanging Item 4 (x=22..25, y=9..17): Tied Aromatic Herb & Garlic Bundle ---
    c.set(22, 9, straw[5]); c.set(23, 9, straw[4])  # raffia twine tie
    c.set(22, 10, wht[6]); c.set(23, 10, crm[5])    # tiny braided garlic bulb
    herb_px = [
        (22, 11, fol[5]), (23, 11, mid[5]), (24, 11, fol[2]),
        (21, 12, fol[0]), (22, 12, fol[6]), (23, 12, fol[4]), (24, 12, mid[4]), (25, 12, fol[1]),
        (22, 13, mid[5]), (23, 13, fol[4]), (24, 13, moss[3]), (25, 13, fol[1]),
        (22, 14, fol[4]), (23, 14, mid[4]), (24, 14, fol[3]), (25, 14, fol[0]),
        (22, 15, fol[3]), (23, 15, fol[5]), (24, 15, fol[2]),
        (22, 16, fol[1]), (23, 16, mid[3]), (24, 16, fol[0]),
    ]
    for hx, hy, hcol in herb_px:
        c.set(hx, hy, hcol)

    # --- Base Detail: 3/4 Wooden Drip Trough (Left/Center) + Chopping Block (Right) ---
    # 1) 3/4 Hollowed Oak Drip Trough (x=5..19, y=22..28)
    c.hline(5, 19, 22, dw[0])
    c.hline(6, 18, 23, ced[4])        # rear trough oak rim
    for ty in (24, 25):
        c.set(5, ty, dw[0])
        for tx in range(6, 19):
            # Sunken stained trough basin w/ pale salt/sawdust granules
            if (tx, ty) in ((8, 24), (11, 25), (15, 24)):
                c.set(tx, ty, straw[4])
            elif (tx, ty) in ((9, 25), (14, 25)):
                c.set(tx, ty, mpl[2]) # cured meat drip stain
            else:
                c.set(tx, ty, dw[2] if ty == 24 else wood[2])
    c.hline(5, 19, 26, ced[5])        # sunlit front oak lip of drip trough
    c.hline(5, 19, 27, wood[3])       # trough front apron
    c.hline(5, 19, 28, dw[0])

    # 2) Thick End-Grain Butcher Chopping Block w/ Steel Cleaver on Right (x=19..26, y=21..28)
    c.hline(19, 26, 21, dw[0])
    for by in range(22, 25):
        c.set(19, by, dw[0])
        c.set(26, by, dw[0])
        for bx in range(20, 26):
            if by == 22:
                bcol = ced[6] if bx < 24 else ced[5]
            elif (bx, by) in ((22, 23), (23, 23)):
                bcol = wood[5]        # end-grain growth ring
            else:
                bcol = ced[5] if bx < 24 else ced[4]
            c.set(bx, by, bcol)

    # Small steel butcher cleaver resting on chopping block top (x=21..25, y=22..24)
    c.set(21, 22, wht[6]); c.set(22, 22, stl[6]); c.set(23, 22, stl[5])  # gleaming blade
    c.set(21, 23, stl[5]); c.set(22, 23, stl[4]); c.set(23, 23, kuro[2])
    c.set(24, 23, dw[1]);  c.set(25, 23, wood[3])                        # riveted wood handle

    # Chopping block front vertical oak stave face (y=25..28)
    c.set(19, 25, dw[0]); c.hline(20, 25, 25, ced[6]); c.set(26, 25, dw[0])
    for by in (26, 27):
        c.set(19, by, dw[0])
        c.set(26, by, dw[0])
        for bx in range(20, 26):
            if by == 26 and bx in (20, 25):
                c.set(bx, by, stl[4])  # iron hoop band around butcher block
            elif by == 26:
                c.set(bx, by, kuro[3])
            else:
                c.set(bx, by, wood[4] if bx < 23 else wood[3])
    c.hline(19, 26, 28, dw[0])

    # Sturdy A-frame foot pads (x=2..5 & x=26..29, y=29) + under-trough floor shadow
    c.hline(2, 5, 29, dw[0])
    c.hline(6, 19, 29, ink[0])
    c.hline(20, 25, 29, dw[0])        # solid chopping block rests on floor
    c.hline(26, 29, 29, dw[0])

    # --- Grounded Floor Shadow (y=29..31 + right cast x=29..30) ---
    for y in range(29, 32):
        for x in range(2, 31):
            if y == 31 and (x < 4 or x > 29):
                continue
            c.shadow(x, y, core=(y <= 30 and 3 <= x <= 28))
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("ai-ogv2-meat-hooks.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    generators = [
        gen_accessory_case,
        gen_bread_shelf_pie,
        gen_case_scroll,
        gen_chained_bookcase,
        gen_display_apple,
        gen_display_bread,
        gen_meat_hooks,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)} ({Image.open(out).size})")


if __name__ == "__main__":
    main()
