#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c48_jp_trad_ryokan.

Generates 10 jp_city traditional Japanese home & ryokan/hotel interior 3/4 top-down sprites:
  1. jp-ogv2-in-butsudan.png         (16x32, 1x2) - Household Buddhist altar w/ roof cornice, gold niche, incense & candle
  2. jp-ogv2-in-chigaidana.png       (16x48, 1x3) - Washitsu staggered decorative shelving alcove w/ vase, scroll & bonsai
  3. jp-ogv2-in-h2-old-tansu.png     (32x32, 2x2) - Stepped aged-keyaki staircase chest (kaidan-dansu) w/ iron fittings
  4. jp-ogv2-in-tansu.png            (16x32, 1x2) - Paulownia kimono chest (kiri-dansu) w/ 4 drawers & iron ring pulls
  5. jp-ogv2-in-ht-engawa-chairs.png (32x32, 2x2) - Ryokan hiroen sunroom pair of low wicker/wood armchairs & tea table
  6. jp-ogv2-in-ht-front.png         (16x16, 1x1) - Hotel/ryokan walnut & marble reception counter w/ bell & ledger
  7. jp-ogv2-in-ht-slipper-rack.png  (16x32, 1x2) - Wooden entrance guest-slipper rack w/ 3 shelves of beige/navy slippers
  8. jp-ogv2-in-ht-ice-machine.png   (16x32, 1x2) - Hotel hallway stainless ice dispenser w/ cyan ICE indicator & chute
  9. jp-ogv2-in-fridge.png           (16x32, 1x2) - Japanese apartment 2-door refrigerator w/ top box, handles & magnets
  10. jp-ogv2-in-washing-machine.png (16x16, 1x1) - Compact top-load apartment washing machine w/ smoked-blue flip lid

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted contours (zero `#000000` pixels).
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
# 1. jp-ogv2-in-butsudan.png (16x32, 1x2)
# Traditional Japanese household Buddhist altar cabinet (仏壇) in 3/4 top-down
# =============================================================================
def gen_butsudan() -> Path:
    c = Canvas(16, 32)
    dw, aka, cha = R["darkwood"], R["aka"], R["cha"]
    yel, org, red = R["yellow"], R["orange"], R["red"]
    wht, crm, fol = R["white"], R["cream"], R["foliage"]

    # --- 3/4 Beveled Ebony & Mahogany-Lacquer Roof Cornice (x=1..14, y=2..8 = 7px top depth) ---
    c.hline(3, 12, 2, dw[1])
    c.set(3, 2, yel[3]); c.set(12, 2, yel[2])  # rear brass corner ornaments

    # Visible 3/4 lacquered roof top deck w/ recessed urushi coffer & gold pinstripe (y=3..6)
    for y in range(3, 7):
        c.set(2, y, dw[1])
        c.set(13, y, dw[0])
        for x in range(3, 13):
            if y == 3:
                col = aka[2] if x < 9 else aka[1]
            elif x in (3, 12):
                col = aka[2] if x == 3 else dw[2]
            elif y == 6:
                col = aka[3] if x < 9 else aka[2]  # sunlit inner roof catch-light
            elif (x, y) in ((4, 4), (11, 4)):
                col = yel[2]  # subtle gold-lacquer corner inlay
            elif x + y in (8, 9):
                col = cha[2]  # warm diagonal urushi lacquer gleam
            else:
                col = aka[1] if x < 9 else dw[1]
            c.set(x, y, col)

    # Overhanging beveled front cornice w/ brass end-caps & central gold family crest (y=7..8)
    c.set(1, 7, yel[4]); c.set(14, 7, yel[3])
    c.hline(2, 6, 7, aka[3])
    c.set(7, 7, yel[5]); c.set(8, 7, yel[4])  # central gold crest (紋)
    c.hline(9, 13, 7, aka[2])

    # Stepped cornice molding & overhang shadow + 3/4 top edge of open folding doors (y=8)
    c.set(1, 8, cha[3]); c.set(2, 8, yel[4])  # 3/4 top thickness of left open door
    c.hline(3, 12, 8, dw[0])
    c.set(13, 8, yel[3]); c.set(14, 8, cha[2])  # 3/4 top thickness of right open door

    # --- Open Double Folding Doors + Warm Gold-Leaf Shrine Niche (y=9..18) ---
    for y in range(9, 19):
        # Left open folding door wing (x=1..2): dark lacquer frame + gilded inner leaf
        c.set(1, y, yel[3] if y in (11, 16) else dw[1])
        c.set(2, y, yel[2] if y == 13 else (yel[4] if y < 15 else yel[3]))
        # Right open folding door wing (x=13..14): gilded inner leaf + lacquer frame
        c.set(13, y, org[3] if y == 13 else (yel[3] if y < 15 else yel[2]))
        c.set(14, y, yel[2] if y in (11, 16) else dw[0])
        # Shrine cabinet outer ebony pillars (x=3 & x=12)
        c.set(3, y, dw[1])
        c.set(12, y, dw[0])

    # Radiant gold-leaf interior backdrop (x=4..11, y=9..15)
    for y in range(9, 16):
        for x in range(4, 12):
            if y == 9:
                # Carved golden keman canopy valance
                col = yel[5] if x in (6, 9) else (aka[2] if x in (4, 11) else yel[3])
            elif 6 <= x <= 9 and 10 <= y <= 13:
                col = yel[5] if (x + y) % 2 == 0 else yel[4]  # luminous central halo
            elif x in (4, 11):
                col = org[3] if y > 12 else yel[3]
            else:
                col = yel[4] if x < 9 else yel[3]
            c.set(x, y, col)

    # Central Honzon / Golden Amida Figure on Lotus Pedestal (x=7..8, y=10..15)
    c.set(7, 10, wht[6]); c.set(8, 10, yel[5])  # mandorla crown highlight
    c.set(7, 11, org[4]); c.set(8, 11, cha[4])  # serene head/halo
    c.set(7, 12, yel[5]); c.set(8, 12, org[4])  # gilded robe
    c.set(7, 13, org[4]); c.set(8, 13, yel[2])
    c.hline(6, 9, 14, cha[3])                   # carved lotus dais
    c.set(7, 14, yel[4]); c.set(8, 14, yel[3])

    # 3/4 Dark-Crimson Lacquer Altar Shelf (須弥壇, x=4..11, y=15..18)
    c.hline(4, 11, 15, aka[2])
    c.hline(4, 11, 16, aka[3])
    c.hline(4, 11, 17, aka[1])
    c.hline(3, 12, 18, dw[1])

    # Altar Props:
    # 1) Flickering Altar Candle on Brass Stand (left x=5, y=13..17)
    c.set(5, 13, wht[6])                        # bright flame tip
    c.set(5, 14, org[5]); c.set(4, 14, yel[5])  # warm flickering flame & glow
    c.set(5, 15, wht[6]); c.set(5, 16, crm[5])  # white wax taper candle
    c.set(5, 17, yel[4])                        # brass candlestick base

    # 2) Tiny Brass Incense Bowl (香炉) in center (x=7..8, y=14..17)
    c.set(8, 14, crm[5])                        # delicate rising incense wisp
    c.set(7, 15, red[4])                        # glowing incense tip
    c.set(7, 16, yel[5]); c.set(8, 16, yel[3])  # gleaming brass bowl rim
    c.set(7, 17, yel[3]); c.set(8, 17, yel[1])  # footed bronze censer base

    # 3) Tiny Brass Flower Vase (花立) w/ green shikimi sprig on right (x=10, y=14..17)
    c.set(10, 14, fol[5]); c.set(10, 15, fol[3])
    c.set(10, 16, yel[4]); c.set(10, 17, yel[2])

    # --- Projecting 3/4 Waist Ledge + Lower Mahogany Drawers & Cupboard (x=2..13, y=19..28) ---
    # 3/4 slide-out offering shelf ledge (膳引き) reinforcing 3/4 perspective (y=19..20)
    c.set(2, 19, dw[1]); c.hline(3, 8, 19, aka[3]); c.hline(9, 12, 19, aka[2]); c.set(13, 19, dw[1])
    c.set(2, 20, dw[0]); c.hline(3, 8, 20, cha[2]); c.hline(9, 12, 20, aka[1]); c.set(13, 20, dw[0])

    # Upper pair of incense/juzu drawers (y=21..23)
    c.vline(2, 21, 28, dw[1])
    c.vline(13, 21, 28, dw[0])
    c.hline(3, 12, 21, dw[0])
    for dx0, dx1, pull_x in ((3, 7, 5), (8, 12, 10)):
        c.rect(dx0, 22, dx1, 23, aka[1] if dx0 == 3 else dw[2])
        c.hline(dx0, dx1, 22, cha[2] if dx0 == 3 else aka[1])
        c.set(pull_x, 22, yel[4])
    c.vline(7, 21, 27, dw[0])  # center seam

    # Lower double lacquer cupboard doors w/ brass center clasp (y=24..27)
    c.hline(3, 12, 24, dw[0])
    for dx0, dx1 in ((3, 6), (9, 12)):
        c.rect(dx0, 25, dx1, 27, aka[1] if dx0 == 3 else dw[2])
        c.set(dx0, 25, cha[2] if dx0 == 3 else aka[1])
    # Ornate circular brass center lockplate (x=7..8, y=25..26)
    c.set(7, 25, yel[5]); c.set(8, 25, yel[3])
    c.set(7, 26, yel[3]); c.set(8, 26, yel[2])
    c.hline(3, 12, 27, dw[1])

    # Sturdy ebony base plinth w/ brass corner shoes (y=28)
    c.hline(2, 13, 28, dw[0])
    c.set(2, 28, yel[3]); c.set(13, 28, yel[2])

    # --- Grounded Floor Contact Shadow (y=29..30 + right cast x=14) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(4, 13):
        c.shadow(x, 30, core=False)
    for y in range(25, 29):
        c.shadow(14, y, core=(y >= 27))

    return c.save("jp-ogv2-in-butsudan.png")


# =============================================================================
# 2. jp-ogv2-in-chigaidana.png (16x48, 1x3)
# Washitsu staggered decorative shelving alcove (違い棚) in 3/4 top-down
# =============================================================================
def gen_chigaidana() -> Path:
    c = Canvas(16, 48)
    wood, ced, dw = R["wood"], R["cedar"], R["darkwood"]
    crm, strw, wht = R["cream"], R["straw"], R["white"]
    mid, fol, pnk = R["midori"], R["foliage"], R["pink"]
    aka, red, yel, til = R["aka"], R["red"], R["yellow"], R["tile"]

    # --- 3/4 Warm Cedar Top Alcove Frame / Roof Slab (x=1..14, y=2..8 = 7px top depth) ---
    c.hline(2, 13, 2, wood[1])
    for y in range(3, 7):
        c.set(1, y, wood[1])
        c.set(14, y, wood[1])
        for x in range(2, 14):
            if y == 3:
                col = ced[6] if x < 10 else ced[5]
            elif y == 5:
                col = ced[4] if x < 10 else ced[3]  # subtle hinoki plank joinery seam
            elif x + y in (9, 10):
                col = ced[6]                        # warm diagonal hinoki sheen
            else:
                col = ced[5] if x < 9 else ced[4]
            c.set(x, y, col)

    # Overhanging front cedar lintel bullnose & deep alcove lintel shadow (y=7..8)
    c.set(1, 7, wood[1]); c.hline(2, 9, 7, ced[6]); c.hline(10, 13, 7, ced[5]); c.set(14, 7, wood[1])
    c.hline(1, 14, 8, wood[0])

    # --- Open Washitsu Alcove w/ Sand-Plaster Wall & Cedar Pillars (y=9..34) ---
    for y in range(9, 35):
        # Left sunlit cedar pillar (x=1..2)
        c.set(1, y, wood[1])
        c.set(2, y, ced[5] if y < 24 else ced[4])
        # Right cedar tokobashira pillar (x=13..14)
        c.set(13, y, ced[3] if y < 24 else wood[4])
        c.set(14, y, wood[1])
        # Warm juraku sand-plaster back wall (x=3..12)
        for x in range(3, 13):
            if y == 9:
                col = strw[2]
            elif y == 10 or x == 3:
                col = crm[2]  # subtle inset shadow from lintel & left pillar
            elif (x + y * 3) % 11 == 0:
                col = strw[4]  # subtle natural sand-plaster texture fleck
            else:
                col = crm[4] if x < 10 else crm[3]
            c.set(x, y, col)

    # --- Staggered Shelf 1 (Upper Right Shelf / 上段棚, x=6..12, y=16..18) ---
    # Upturned fudegaeshi scroll-stop lip at left tip (x=6, y=15)
    c.set(6, 15, ced[5]); c.set(6, 16, ced[6])
    # Visible 2px 3/4 cedar shelf top surface (y=16..17) + front edge (y=18)
    c.hline(7, 12, 16, ced[5])
    c.hline(6, 12, 17, ced[6])
    c.hline(6, 12, 18, wood[3])
    c.hline(7, 12, 19, crm[2])  # soft wall shadow under upper shelf

    # Prop 1 on Upper Shelf: Graceful Celadon Vase w/ Plum Sprig (x=8..11, y=9..16)
    c.set(10, 9, pnk[5]); c.set(11, 10, pnk[4]); c.set(9, 10, wood[3])  # dainty plum blossom twig
    c.set(9, 11, mid[6]); c.set(10, 11, mid[4])                         # flared celadon neck
    c.set(8, 12, mid[5]); c.set(9, 12, wht[6]); c.set(10, 12, mid[5]); c.set(11, 12, mid[3])
    c.set(8, 13, mid[5]); c.set(9, 13, mid[6]); c.set(10, 13, mid[4]); c.set(11, 13, mid[3])
    c.set(8, 14, mid[4]); c.set(9, 14, mid[5]); c.set(10, 14, mid[4]); c.set(11, 14, mid[2])
    c.set(9, 15, mid[3]); c.set(10, 15, mid[2])                         # footed celadon base
    c.hline(9, 11, 16, ced[3])                                          # contact shadow on shelf

    # Slender Vertical Connecting Strut (海老束 ebizuka, x=7, y=18..23)
    c.vline(7, 18, 23, wood[3])
    c.vline(8, 19, 22, crm[2])

    # --- Staggered Shelf 2 (Lower Left Shelf / 下段棚, x=3..10, y=23..25) ---
    c.set(10, 22, ced[5])        # right fudegaeshi upturned tip
    c.hline(3, 10, 23, ced[5])   # 3/4 top surface rear row
    c.hline(3, 10, 24, ced[6])   # 3/4 top surface sunlit front row
    c.hline(3, 10, 25, wood[3])  # shelf front thickness
    c.hline(3, 10, 26, crm[2])   # soft shadow cast onto plaster wall

    # Prop 2 on Lower Shelf: Small Pine Bonsai + Crimson Lacquer Tea Caddy (棗)
    # Pine bonsai in shallow indigo-ceramic pot (x=4..6, y=19..23)
    c.set(5, 19, fol[5]); c.set(6, 19, fol[4])
    c.set(4, 20, fol[5]); c.set(5, 20, fol[4]); c.set(6, 20, fol[2])
    c.set(4, 21, fol[3]); c.set(5, 21, wood[4])  # gnarled bonsai trunk
    c.set(4, 22, til[4]); c.set(5, 22, til[3]); c.set(6, 22, til[2])  # glazed ceramic bonsai pot
    c.hline(4, 6, 23, ced[3])
    # Lacquered natsume tea caddy on right of lower shelf (x=8..9, y=21..23)
    c.set(8, 21, aka[4]); c.set(9, 21, yel[4])   # gold maki-e accent lid
    c.set(8, 22, aka[3]); c.set(9, 22, aka[1])
    c.hline(8, 9, 23, ced[3])

    # --- 3/4 Polished Cedar Alcove Deck (地板, x=2..13, y=31..34) + Folded Brocade Scroll ---
    c.hline(3, 12, 31, ced[4])
    c.hline(3, 12, 32, ced[5])
    c.hline(2, 13, 33, ced[6])
    c.set(1, 34, wood[1]); c.hline(2, 9, 34, wood[4]); c.hline(10, 13, 34, wood[3]); c.set(14, 34, wood[1])

    # Prop 3 on Alcove Deck: Rolled/Folded Silk Brocade Scroll (巻物, x=4..11, y=29..32)
    c.hline(5, 11, 32, ced[3])  # scroll contact shadow on cedar deck
    c.set(4, 30, yel[4]); c.set(4, 31, wood[2])   # left wooden/ivory roller knob
    c.hline(5, 10, 29, crm[6])                    # sunlit silk brocade top
    c.hline(5, 10, 30, mid[6])                    # pale celadon-silk brocade band
    c.hline(5, 10, 31, crm[4])                    # shaded underside
    c.set(7, 29, red[4]); c.set(7, 30, red[3]); c.set(7, 31, red[2])  # crimson silk tie cord
    c.set(11, 30, yel[3]); c.set(11, 31, wood[2]) # right roller knob

    # --- Bottom Sliding Shoji / Cedar Cupboard (地袋, x=1..14, y=35..44) ---
    c.hline(1, 14, 35, wood[0])  # overhang shadow under alcove deck
    for y in range(36, 44):
        c.set(1, y, wood[1])
        c.set(14, y, wood[1])

    # Left recessed shoji/fusuma sliding door (x=2..7, y=36..43)
    c.rect(2, 36, 7, 41, crm[6])
    c.hline(2, 7, 36, crm[3])  # upper track shadow
    c.hline(2, 7, 38, ced[4])  # delicate kumiko horizontal muntin
    c.hline(2, 7, 41, ced[4])
    c.vline(4, 36, 41, ced[4]) # kumiko vertical muntin
    c.set(6, 39, dw[2]); c.set(6, 40, yel[3])  # recessed hikite finger pull
    c.rect(2, 42, 7, 43, ced[4])               # warm cedar lower waist board (腰板)

    # Center sliding-door overlap stile (x=7..8)
    c.vline(7, 36, 43, wood[3])

    # Right front-track shoji/cedar sliding door (x=8..13, y=36..43)
    c.rect(8, 36, 13, 41, crm[5])
    c.hline(8, 13, 36, crm[3])
    c.hline(8, 13, 38, ced[3])
    c.hline(8, 13, 41, ced[3])
    c.vline(11, 36, 41, ced[3])
    c.set(9, 39, dw[2]); c.set(9, 40, yel[3])  # hikite finger pull
    c.rect(8, 42, 13, 43, wood[5])             # cedar lower waist board

    # Sturdy cedar base sill (y=44)
    c.hline(1, 14, 44, wood[1])
    c.hline(2, 9, 44, wood[2])

    # --- Grounded Floor Contact Shadow (y=45..46 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 45, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 46, core=False)
    for y in range(40, 45):
        c.shadow(14, y, core=(y >= 42))
        if y >= 43:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-chigaidana.png")


# =============================================================================
# 3. jp-ogv2-in-h2-old-tansu.png (32x32, 2x2)
# Iconic Japanese staircase chest of drawers (階段箪笥) in 3/4 top-down
# =============================================================================
def gen_old_tansu() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    fw, cha = R["floorwood"], R["cha"]
    kur, stl = R["kuro"], R["steel"]

    # Helper to paint a rich 3/4 horizontal aged-keyaki step tread slab (5-6px deep!)
    def paint_tread(x0: int, x1: int, y_top: int, y_lip: int) -> None:
        c.hline(x0 + 1, x1 - 1, y_top, dw[1])  # rear timber contour
        for y in range(y_top + 1, y_lip):
            c.set(x0, y, dw[1])
            c.set(x1, y, dw[0])
            for x in range(x0 + 1, x1):
                if y == y_top + 1:
                    col = cha[6] if x < (x0 + x1) // 2 + 1 else cha[5]
                elif y == y_top + 3:
                    col = fw[3]  # warm horizontal plank join seam on tread
                elif (x + y) % 7 == 0:
                    col = ced[6]  # polished keyaki grain highlight
                else:
                    col = fw[4] if x < (x0 + x1) // 2 + 2 else cha[5]
                c.set(x, y, col)
        # Iron corner strap accents on 3/4 top tread corners
        c.set(x0 + 1, y_top + 1, kur[2]); c.set(x1 - 1, y_top + 1, kur[2])
        c.set(x0 + 1, y_lip - 1, kur[2]); c.set(x1 - 1, y_lip - 1, kur[1])
        # Overhanging sunlit front tread bullnose lip + under-lip shadow
        c.set(x0, y_lip, dw[1]); c.set(x1, y_lip, dw[0])
        c.hline(x0 + 1, (x0 + x1) // 2 + 1, y_lip, cha[7])
        c.hline((x0 + x1) // 2 + 2, x1 - 1, y_lip, cha[6])

    # Helper to paint an aged-keyaki front drawer w/ forged-iron ring pull & corner plates
    def paint_drawer(x0: int, x1: int, y0: int, y1: int, two_pulls: bool = False) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    col = cha[5] if x < (x0 + x1) // 2 + 1 else fw[4]  # top catch-light
                elif y == y1:
                    col = dw[3]  # lower drawer bevel
                elif (x * 3 + y) % 8 == 0:
                    col = fw[4]  # warm zelkova/keyaki burl grain wave
                else:
                    col = fw[3] if x < (x0 + x1) // 2 + 1 else cha[3]
                c.set(x, y, col)
        # Forged black-iron corner kanagu plates
        c.set(x0, y0, kur[1]); c.set(x1, y0, kur[1])
        c.set(x0, y1, kur[0]); c.set(x1, y1, kur[0])
        # Forged-iron warabite drawer pulls
        ym = (y0 + y1) // 2
        if two_pulls:
            for px in (x0 + 2, x1 - 2):
                c.set(px, ym, stl[4]); c.set(px, min(y1, ym + 1), kur[0])
        else:
            mx = (x0 + x1) // 2
            c.set(mx, ym, kur[1]); c.set(mx + 1, ym, stl[4])
            if ym + 1 <= y1:
                c.set(mx, ym + 1, kur[0]); c.set(mx + 1, ym + 1, kur[0])

    # --- Unified Keyaki Cabinet Body Fill for the 4 Ascending Steps ---
    # Step 1 column: x=1..8,   front y=23..28, tread y=18..22
    # Step 2 column: x=8..15,  front y=18..28, tread y=13..17
    # Step 3 column: x=15..22, front y=13..28, tread y=8..12
    # Step 4 column: x=22..30, front y=8..28,  tread y=2..7
    c.rect(1, 23, 8, 28, dw[2])
    c.rect(8, 18, 15, 28, dw[2])
    c.rect(15, 13, 22, 28, dw[2])
    c.rect(22, 8, 30, 28, dw[2])

    # Paint the 4 ascending 3/4 horizontal wooden step treads (back-to-front / top-to-bottom)
    paint_tread(22, 30, 2, 7)    # Step 4 (highest right crown deck, 6px top depth!)
    paint_tread(15, 22, 8, 12)   # Step 3 (upper-mid tread, 5px top depth!)
    paint_tread(8, 15, 13, 17)   # Step 2 (lower-mid tread, 5px top depth!)
    paint_tread(1, 8, 18, 22)    # Step 1 (lowest left tread, 5px top depth!)

    # Vertical step riser walls & cabinet structural timber stiles
    c.vline(1, 22, 28, dw[0])
    c.vline(8, 17, 28, dw[1])
    c.vline(15, 12, 28, dw[1])
    c.vline(22, 7, 28, dw[1])
    c.vline(30, 7, 28, dw[0])

    # Crisp overhang shadows directly beneath each overhanging step tread lip
    c.hline(23, 29, 8, dw[0])
    c.hline(16, 21, 13, dw[0])
    c.hline(9, 14, 18, dw[0])
    c.hline(2, 7, 23, dw[0])

    # --- Stepped Compartments, Drawers, Sliding Mizuya & Safe Door ---
    # Step 1 (x=2..7): single sturdy bottom-step drawer (y=24..27)
    paint_drawer(2, 7, 24, 27)

    # Step 2 (x=9..14): upper drawer (y=19..22) + rail (y=23) + lower drawer (y=24..27)
    paint_drawer(9, 14, 19, 22)
    c.hline(9, 14, 23, dw[1])
    paint_drawer(9, 14, 24, 27)

    # Step 3 (x=16..21): upper drawer (y=14..17) + sliding slatted hikido (y=19..22) + lower drawer (y=24..27)
    paint_drawer(16, 21, 14, 17)
    c.hline(16, 21, 18, dw[1])
    # Small sliding vertical-slat cupboard (引き戸) at x=16..21, y=19..22
    for y in range(19, 23):
        for x in range(16, 22):
            if x == 18:
                c.set(x, y, dw[0])  # center sliding door seam
            elif x % 2 == 0:
                c.set(x, y, cha[4])
            else:
                c.set(x, y, fw[2])
    c.set(17, 20, kur[0]); c.set(20, 20, kur[0])  # recessed iron hikite pulls
    c.hline(16, 21, 23, dw[1])
    paint_drawer(16, 21, 24, 27)

    # Step 4 (x=23..29): upper wide drawer (y=9..12) + hinged choba safe door (y=14..21) + deep bottom drawer (y=23..27)
    paint_drawer(23, 29, 9, 12, two_pulls=True)
    c.hline(23, 29, 13, dw[1])

    # Hinged iron-bound safe compartment door (x=23..29, y=14..21)
    for y in range(14, 22):
        for x in range(23, 30):
            if y == 14:
                c.set(x, y, cha[5])
            elif y == 21 or x == 29:
                c.set(x, y, dw[3])
            else:
                c.set(x, y, fw[3] if (x + y) % 5 != 0 else cha[4])
    # Heavy forged-iron strap hinges on left (x=23..24) & circular iron lockplate on right (x=26..28)
    c.hline(23, 24, 15, kur[1]); c.set(24, 15, stl[3])
    c.hline(23, 24, 20, kur[1]); c.set(24, 20, stl[3])
    c.rect(26, 17, 28, 18, kur[1])
    c.set(27, 17, stl[4]); c.set(27, 18, kur[0])  # gleaming keyhole escutcheon

    c.hline(23, 29, 22, dw[1])
    paint_drawer(23, 29, 23, 27, two_pulls=True)

    # Heavy unified base plinth w/ forged-iron corner shoes (y=28)
    c.hline(1, 30, 28, dw[0])
    for ix in (1, 2, 8, 15, 22, 29, 30):
        c.set(ix, 28, kur[0])
    c.set(2, 28, kur[2]); c.set(29, 28, kur[2])

    # --- Grounded Floor Contact Shadow (y=29..30 + right cast x=30..31) ---
    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(4, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 25:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-h2-old-tansu.png")


# =============================================================================
# 4. jp-ogv2-in-tansu.png (16x32, 1x2)
# Traditional paulownia wood kimono chest of drawers (桐箪笥) in 3/4 top-down
# =============================================================================
def gen_tansu() -> Path:
    c = Canvas(16, 32)
    wood, ced, cha = R["wood"], R["cedar"], R["cha"]
    crm, kur, stl = R["cream"], R["kuro"], R["steel"]

    umb_dk = wood[1]  # #33202a warm dark umber contour (zero #000000)

    # --- Sunlit Warm Paulownia (桐) Top Slab: 5px deep visible plane (y=4..8) + rear contour (y=3) ---
    c.hline(2, 13, 3, umb_dk)
    for y in range(4, 8):
        c.set(1, y, umb_dk)
        c.set(14, y, umb_dk)
        for x in range(2, 14):
            if y == 4:
                col = crm[6] if x < 10 else crm[5]
            elif (x, y) in ((5, 5), (6, 5), (10, 6), (11, 6)):
                col = ced[6]  # delicate pale paulownia straight-grain wave
            else:
                col = crm[5] if x < 9 else cha[7]
            c.set(x, y, col)

    # Overhanging sunlit front top slab lip (5th row of top slab, y=8) + forged-iron corner plates
    c.set(1, 8, umb_dk); c.set(14, 8, umb_dk)
    c.hline(2, 9, 8, crm[6])
    c.hline(10, 13, 8, cha[7])
    c.set(2, 4, kur[2]); c.set(13, 4, kur[2])
    c.set(2, 8, kur[2]); c.set(13, 8, kur[1])

    # --- 4 Neat Paulownia Wood-Grain Kimono Drawers w/ Iron Ring Handles (y=9..28) ---
    c.vline(1, 9, 28, umb_dk)
    c.vline(14, 9, 28, umb_dk)

    # Four drawers at y=(10..12), (15..17), (20..22), (25..27) separated by crisp frame rails
    drawer_rows = [
        (9,  10, 12),
        (13, 14, 17),
        (18, 19, 22),
        (23, 24, 27),
    ]
    for rail_y, dy0, dy1 in drawer_rows:
        # Horizontal frame divider / top overhang seam w/ iron end brackets
        c.hline(2, 13, rail_y, wood[2] if rail_y == 9 else ced[3])
        if rail_y in (9, 18):
            c.set(2, rail_y, kur[1]); c.set(13, rail_y, kur[1])

        for y in range(dy0, dy1 + 1):
            for x in range(2, 14):
                if y == dy0:
                    col = crm[6] if x < 9 else crm[5]  # sunlit upper drawer edge
                elif y == dy1:
                    col = ced[4] if x < 9 else ced[3]  # lower drawer bevel
                elif (x + dy0) % 5 == 0:
                    col = ced[6]                       # silky paulownia wood grain
                else:
                    col = cha[7] if x < 9 else ced[5]
                c.set(x, y, col)

        # Forged-iron corner plates on outer drawer corners
        c.set(2, dy1, kur[1]); c.set(13, dy1, kur[1])

        # Central forged-iron keyhole escutcheon (x=7..8)
        hy = dy0 + 1
        c.set(7, hy, kur[2]); c.set(8, hy, kur[1])

        # Twin dark forged-iron ring / warabite bail handles (x=4 & x=11)
        c.set(4, hy, stl[4]); c.set(11, hy, stl[3])
        if hy + 1 <= dy1:
            c.set(4, hy + 1, kur[0]); c.set(11, hy + 1, kur[0])
        else:
            c.set(5, hy, kur[0]); c.set(10, hy, kur[0])

    # Sturdy base plinth rail w/ dark forged-iron corner shoes (y=28)
    c.hline(1, 14, 28, umb_dk)
    c.hline(1, 3, 28, kur[0]); c.set(2, 28, kur[2])
    c.hline(12, 14, 28, kur[0]); c.set(13, 28, kur[1])

    # --- Subtle Floor Contact Shadow (y=29..30 + right cast x=14) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(24, 29):
        c.shadow(14, y, core=(y >= 26))

    return c.save("jp-ogv2-in-tansu.png")


# =============================================================================
# 5. jp-ogv2-in-ht-engawa-chairs.png (32x32, 2x2)
# Classic Japanese ryokan sunroom (広縁) pair of low wicker/wood armchairs & tea table
# =============================================================================
def gen_engawa_chairs() -> Path:
    c = Canvas(32, 32)
    wood, ced, cha = R["wood"], R["cedar"], R["cha"]
    strw, crm, wht = R["straw"], R["cream"], R["white"]
    mos, fol, gls, tel, kur, yel = (
        R["moss"], R["foliage"], R["glass"], R["teal"], R["kuro"], R["yellow"]
    )

    # =========================================================================
    # LEFT CHAIR (x=1..11, y=7..26) — angled slightly 3/4 inward toward table
    # =========================================================================
    # Floor contact shadow under left chair first
    for y in range(24, 28):
        for x in range(2, 12):
            if y == 27 and (x < 3 or x > 10):
                continue
            c.shadow(x, y, core=(y <= 26 and 3 <= x <= 10))

    # Curved bentwood & woven-rattan backrest (x=1..9, y=7..15)
    c.hline(3, 7, 7, wood[1])
    c.set(2, 8, wood[1]); c.hline(3, 7, 8, ced[6]); c.set(8, 8, ced[5]); c.set(9, 8, wood[2])
    c.set(1, 9, wood[1]); c.set(2, 9, ced[6]); c.hline(3, 8, 9, strw[4]); c.set(9, 9, wood[2])
    # Woven rattan outer-left side panel & rim wrapping forward (x=1..3, y=10..15)
    for y in range(10, 16):
        c.set(1, y, wood[1])
        c.set(2, y, ced[5] if y % 2 == 0 else strw[3])
        c.set(3, y, wood[3])

    # Plump olive-green lumbar/back cushion seen in 3/4 angle (x=3..8, y=9..14)
    for y in range(10, 15):
        for x in range(3, 9):
            if x == 8 and y == 10:
                continue
            if y == 10 or x == 3:
                col = mos[5]  # sunlit olive cushion crest
            elif y == 14:
                col = mos[2]  # cushion tuck crease
            else:
                col = mos[4] if x < 7 else mos[3]
            c.set(x, y, col)

    # Inner right curved wooden armrest sloping forward-right (x=8..11, y=11..15)
    c.set(8, 11, ced[6]); c.set(9, 11, ced[5])
    c.set(9, 12, ced[6]); c.set(10, 12, cha[6])
    c.set(10, 13, ced[5]); c.set(11, 13, wood[3])
    c.set(10, 14, wood[4]); c.set(11, 14, wood[1])

    # Broad 3/4 horizontal plump cream seat cushion (x=3..10, y=14..20 = 7px seat plane!)
    for y in range(14, 20):
        for x in range(3, 11):
            if y == 14 and x == 10:
                continue
            if y == 19:
                col = crm[4] if x < 8 else crm[3]  # plump front cushion roll
            elif (x, y) in ((6, 16), (7, 16)):
                col = crm[4]                       # subtle center cushion button tuft
            elif x < 8 and y < 18:
                col = wht[6] if (x + y == 19) else crm[6]
            else:
                col = crm[5]
            c.set(x, y, col)
    # Front vertical cushion piping & cedar seat apron (y=20..21)
    c.hline(3, 10, 20, crm[3])
    c.hline(2, 10, 21, ced[4]); c.set(2, 21, wood[1]); c.set(10, 21, wood[2])

    # Outer left curved wooden armrest sweeping forward (x=1..6, y=14..19)
    c.set(1, 14, wood[1]); c.set(2, 14, ced[6]); c.set(3, 14, ced[5])
    c.set(1, 15, wood[1]); c.set(2, 15, ced[6]); c.set(3, 15, cha[6])
    c.set(2, 16, wood[1]); c.set(3, 16, ced[6]); c.set(4, 16, ced[5])
    c.set(3, 17, wood[2]); c.set(4, 17, ced[6]); c.set(5, 17, cha[5])
    c.set(4, 18, wood[2]); c.set(5, 18, ced[5]); c.set(6, 18, wood[4])

    # Low bentwood sled legs under left chair (y=21..25)
    c.vline(2, 17, 24, wood[2]); c.vline(3, 21, 25, ced[4]); c.set(3, 25, wood[1])
    c.vline(6, 19, 25, ced[5]); c.vline(7, 22, 25, wood[2])
    c.vline(10, 15, 23, wood[3]); c.set(10, 24, wood[1])
    c.hline(3, 7, 24, wood[3])  # low sled runner bar

    # =========================================================================
    # RIGHT CHAIR (x=20..30, y=7..26) — angled slightly 3/4 inward toward table
    # =========================================================================
    for y in range(24, 28):
        for x in range(20, 30):
            if y == 27 and (x < 21 or x > 28):
                continue
            c.shadow(x, y, core=(y <= 26 and 21 <= x <= 28))

    # Curved bentwood & woven-rattan backrest (x=22..30, y=7..15)
    c.hline(24, 28, 7, wood[1])
    c.set(22, 8, wood[2]); c.set(23, 8, ced[6]); c.hline(24, 28, 8, ced[5]); c.set(29, 8, wood[1])
    c.set(22, 9, wood[2]); c.hline(23, 28, 9, strw[4]); c.set(29, 9, ced[4]); c.set(30, 9, wood[1])
    for y in range(10, 16):
        c.set(28, y, wood[3])
        c.set(29, y, ced[4] if y % 2 == 0 else strw[2])
        c.set(30, y, wood[1])

    # Plump olive-green lumbar/back cushion (x=23..28, y=10..14)
    for y in range(10, 15):
        for x in range(23, 29):
            if x == 23 and y == 10:
                continue
            if y == 10 or x == 23:
                col = mos[5]
            elif y == 14:
                col = mos[2]
            else:
                col = mos[4] if x < 26 else mos[3]
            c.set(x, y, col)

    # Inner left curved wooden armrest sloping forward-left (x=20..23, y=11..14)
    c.set(22, 11, ced[6]); c.set(23, 11, ced[5])
    c.set(21, 12, ced[6]); c.set(22, 12, cha[5])
    c.set(20, 13, ced[5]); c.set(21, 13, wood[3])
    c.set(20, 14, wood[2]); c.set(21, 14, wood[4])

    # Broad 3/4 horizontal plump cream seat cushion (x=21..28, y=14..20 = 7px seat plane!)
    for y in range(14, 20):
        for x in range(21, 29):
            if y == 14 and x == 21:
                continue
            if y == 19:
                col = crm[4] if x < 25 else crm[3]
            elif (x, y) in ((24, 16), (25, 16)):
                col = crm[4]
            elif x < 25 and y < 18:
                col = wht[6] if (x + y == 38) else crm[6]
            else:
                col = crm[5]
            c.set(x, y, col)
    c.hline(21, 28, 20, crm[3])
    c.hline(21, 29, 21, ced[4]); c.set(21, 21, wood[2]); c.set(29, 21, wood[1])

    # Outer right curved wooden armrest sweeping forward (x=25..30, y=14..18)
    c.set(28, 14, ced[5]); c.set(29, 14, ced[4]); c.set(30, 14, wood[1])
    c.set(28, 15, ced[5]); c.set(29, 15, wood[5]); c.set(30, 15, wood[1])
    c.set(27, 16, ced[6]); c.set(28, 16, ced[4]); c.set(29, 16, wood[1])
    c.set(26, 17, ced[5]); c.set(27, 17, wood[5]); c.set(28, 17, wood[1])
    c.set(25, 18, ced[5]); c.set(26, 18, wood[4]); c.set(27, 18, wood[1])

    # Low bentwood sled legs under right chair (y=21..25)
    c.vline(21, 15, 23, wood[3]); c.set(21, 24, wood[1])
    c.vline(24, 22, 25, wood[3]); c.vline(25, 19, 25, ced[4])
    c.vline(28, 21, 25, wood[4]); c.vline(29, 17, 24, wood[1]); c.set(28, 25, wood[1])
    c.hline(24, 28, 24, wood[3])

    # =========================================================================
    # CENTRAL ROUND GLASS-TOP TEA TABLE (x=11..20, y=13..27) w/ Teapot & 2 Cups
    # =========================================================================
    for x in range(12, 21):
        c.shadow(x, 26, core=(13 <= x <= 19))
    for x in range(13, 20):
        c.shadow(x, 27, core=False)

    # Tapered wooden table legs & lower woven rattan shelf (y=19..26)
    c.vline(12, 18, 25, wood[3]); c.set(12, 25, wood[1])
    c.vline(19, 18, 25, wood[2]); c.set(19, 25, wood[0])
    c.vline(14, 20, 26, ced[4]); c.set(14, 26, wood[1])
    c.vline(17, 20, 26, wood[4]); c.set(17, 26, wood[1])
    # Small circular woven rattan magazine shelf under glass (x=13..18, y=22..23)
    c.hline(13, 18, 22, strw[4])
    c.hline(13, 18, 23, wood[3])

    # Elliptical 3/4 Round Bentwood Rim + Tempered Glass Top (x=11..20, y=13..19 = 7px deep!)
    for y in range(13, 20):
        for x in range(11, 21):
            dx = (x - 15.5) / 4.8
            dy = (y - 16.0) / 3.4
            d2 = dx * dx + dy * dy
            if d2 > 1.08:
                continue
            elif d2 >= 0.62:
                # Bentwood circular tabletop bezel rim
                if y == 19:
                    c.set(x, y, wood[2])
                elif x + y < 31:
                    c.set(x, y, ced[6] if y <= 15 else ced[5])
                else:
                    c.set(x, y, wood[4])
            else:
                # Translucent aqua tempered glass top w/ diagonal sheen
                if x + y == 29:
                    c.set(x, y, wht[6])
                elif x + y == 30:
                    c.set(x, y, gls[6])
                else:
                    c.set(x, y, gls[5] if y < 17 else tel[3])

    # Tiny Kyusu Teapot (急須) + Two Yunomi Green-Tea Cups on Table:
    # 1) Dark-iron/tokoname teapot at x=15..17, y=13..15
    c.set(16, 13, yel[4])                        # tiny brass lid finial
    c.set(15, 14, cha[3]); c.set(16, 14, cha[2]); c.set(17, 14, kur[2]); c.set(18, 14, wood[2])  # side handle
    c.set(15, 15, kur[2]); c.set(16, 15, kur[1]); c.set(14, 14, kur[2])                          # spout left
    # 2) Left white ceramic yunomi cup w/ bright sencha green tea (x=13, y=16..17)
    c.set(13, 16, fol[5]); c.set(13, 17, wht[6])
    # 3) Right ceramic yunomi cup w/ bright sencha green tea (x=17, y=16..17)
    c.set(17, 16, fol[5]); c.set(17, 17, crm[6])

    return c.save("jp-ogv2-in-ht-engawa-chairs.png")


# =============================================================================
# 6. jp-ogv2-in-ht-front.png (16x16, 1x1)
# Business-hotel/ryokan reception counter module in 3/4 top-down
# =============================================================================
def gen_ht_front() -> Path:
    c = Canvas(16, 16)
    dw, wood, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    crm, wht, yel, nav, ink = R["cream"], R["white"], R["yellow"], R["navy"], R["ink"]

    # --- Broad Polished Walnut & Cream-Marble Top Desk Slab (x=1..14, y=1..7 = 7px / 50% H) ---
    c.hline(2, 13, 1, dw[1])
    for y in range(2, 6):
        c.set(1, y, dw[1])
        c.set(14, y, dw[0])
        # Polished walnut side trim (x=2, x=13) framing inlaid cream-marble desk top (x=3..12)
        c.set(2, y, cha[6] if y < 4 else cha[5])
        c.set(13, y, cha[4])
        for x in range(3, 13):
            if (x, y) in ((9, 3), (8, 4)):
                col = crm[4]  # subtle marble vein
            elif x + y in (7, 8):
                col = wht[6]
            else:
                col = crm[6] if x < 9 else crm[5]
            c.set(x, y, col)

    # Overhanging polished walnut bullnose front lip & under-lip shadow (y=6..7)
    c.set(1, 6, dw[1]); c.hline(2, 9, 6, cha[6]); c.hline(10, 13, 6, cha[5]); c.set(14, 6, dw[0])
    c.hline(1, 14, 7, dw[0])
    c.hline(2, 13, 7, dw[1])

    # Countertop Props:
    # 1) Open Indigo-Bound Guest Ledger (宿帳, x=3..8, y=2..5)
    c.rect(3, 2, 8, 5, nav[1])
    c.rect(4, 2, 5, 4, wht[6])  # sunlit left ledger page
    c.rect(6, 2, 7, 4, crm[5])  # right ledger page
    c.set(4, 3, ink[2]); c.set(7, 3, ink[2])  # neat guest-name ink lines
    c.set(5, 5, R["red"][3])    # tiny red bookmark ribbon

    # 2) Tiny Gleaming Brass Service Bell on right (x=10..12, y=2..5)
    c.set(11, 2, yel[5])                                              # striker pin
    c.set(10, 3, wht[6]); c.set(11, 3, yel[5]); c.set(12, 3, yel[3])  # brass bell dome
    c.set(10, 4, dw[1]); c.set(11, 4, yel[2]); c.set(12, 4, dw[1])    # bronze bell base
    c.set(12, 5, crm[3])                                              # soft shadow on marble

    # --- Paneled Warm-Wood Front & Plinth (x=1..14, y=8..14) ---
    for y in range(8, 14):
        c.set(1, y, dw[1])
        c.set(14, y, dw[0])
        c.set(2, y, ced[5] if y < 12 else wood[5])
        c.set(13, y, wood[3])

    # Sunken molded warm-cedar front panel w/ vertical kumiko stiles (x=3..12, y=8..12)
    c.hline(3, 12, 8, dw[2])
    for y in range(9, 13):
        for x in range(3, 13):
            if y == 12:
                col = ced[5] if x < 9 else wood[5]
            elif x in (6, 9):
                col = wood[3]  # vertical wood paneling groove
            else:
                col = ced[4] if x < 9 else wood[5]
            c.set(x, y, col)

    # Recessed walnut & brass toe-kick plinth (y=13..14)
    c.hline(3, 12, 13, dw[2])
    c.set(5, 13, yel[3]); c.set(10, 13, yel[2])  # subtle brass plinth accents
    c.hline(1, 14, 14, dw[0])

    # --- Grounded Floor Shadow (y=15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 15, core=(3 <= x <= 13))
    c.shadow(15, 13, core=False)
    c.shadow(15, 14, core=False)

    return c.save("jp-ogv2-in-ht-front.png")


# =============================================================================
# 7. jp-ogv2-in-ht-slipper-rack.png (16x32, 1x2)
# Ryokan/hotel wooden entrance guest-slipper rack in 3/4 top-down
# =============================================================================
def gen_ht_slipper_rack() -> Path:
    c = Canvas(16, 32)
    wood, ced, cha, dw = R["wood"], R["cedar"], R["cha"], R["darkwood"]
    crm, cw, nav = R["cream"], R["coolwhite"], R["navy"]

    umb_dk = wood[1]  # #33202a warm dark cedar contour

    # --- Visible 3/4 Warm Hinoki/Cedar Top Cap Board (x=1..14, y=3..8 = 6px top depth) ---
    c.hline(2, 13, 3, umb_dk)
    for y in range(4, 8):
        c.set(1, y, umb_dk)
        c.set(14, y, umb_dk)
        for x in range(2, 14):
            if y == 4:
                col = ced[6] if x < 10 else ced[5]
            elif (x, y) in ((3, 5), (12, 5)):
                col = wood[4]  # exposed wooden tenon joinery pegs on top cap
            elif y == 7:
                col = ced[6] if x < 10 else cha[6]  # sunlit front lip bevel
            else:
                col = ced[5] if x < 9 else ced[4]
            c.set(x, y, col)
    c.set(1, 8, umb_dk); c.hline(2, 13, 8, wood[3]); c.set(14, 8, umb_dk)

    # --- Side Wooden Uprights & Recessed Slatted Back (y=9..27) ---
    for y in range(9, 28):
        c.set(1, y, umb_dk)
        c.set(2, y, ced[5] if y < 21 else ced[4])
        c.set(13, y, wood[5] if y < 21 else wood[4])
        c.set(14, y, umb_dk)
        for x in range(3, 13):
            c.set(x, y, dw[1] if y in (9, 15, 21) else wood[2])

    # Helper to paint one pair of 3/4 angled guest slippers (4px wide x 4px tall)
    def slipper_pair(px: int, py: int, kind: str) -> None:
        # Left shoe (px..px+1) & Right shoe (px+2..px+3)
        for shoe_dx in (0, 2):
            sx = px + shoe_dx
            if kind == "navy":
                # Closed rounded navy vamp (top 2px) + tiny white hotel emblem + cream heel insole
                c.set(sx, py, nav[4]); c.set(sx + 1, py, nav[3])
                c.set(sx, py + 1, cw[5] if shoe_dx == 0 else nav[4])
                c.set(sx + 1, py + 1, nav[2])
                c.set(sx, py + 2, crm[5]); c.set(sx + 1, py + 2, crm[3])
                c.set(sx, py + 3, crm[4]); c.set(sx + 1, py + 3, nav[1])
            else:
                # Warm beige linen vamp (top 2px) + tan cushioned heel footbed
                c.set(sx, py, crm[6]); c.set(sx + 1, py, crm[5])
                c.set(sx, py + 1, crm[5]); c.set(sx + 1, py + 1, crm[4])
                c.set(sx, py + 2, ced[5]); c.set(sx + 1, py + 2, wood[4])
                c.set(sx, py + 3, crm[3]); c.set(sx + 1, py + 3, wood[3])

    # 3 Angled Shelves Lined with Alternating Navy & Beige Guest Slipper Pairs:
    # Shelf 1 (y=10..14): Navy pair + Beige pair
    slipper_pair(3, 10, "navy")
    slipper_pair(8, 10, "beige")
    c.hline(3, 9, 14, ced[5]); c.hline(10, 12, 14, ced[4])

    # Shelf 2 (y=16..20): Beige pair + Navy pair
    slipper_pair(3, 16, "beige")
    slipper_pair(8, 16, "navy")
    c.hline(3, 9, 20, ced[5]); c.hline(10, 12, 20, ced[4])

    # Shelf 3 (y=22..26): Navy pair + Beige pair
    slipper_pair(3, 22, "navy")
    slipper_pair(8, 22, "beige")
    c.hline(3, 9, 26, ced[5]); c.hline(10, 12, 26, wood[5])

    # --- Lower Stretcher Rail & Wooden Rack Feet (y=27..29) ---
    c.hline(2, 13, 27, wood[3])
    # Open under-rack shadow gap (x=4..11, y=28)
    c.hline(4, 11, 28, R["ink"][0])
    # Left foot (x=1..3, y=28..29) & Right foot (x=12..14, y=28..29)
    c.set(1, 28, umb_dk); c.set(2, 28, ced[4]); c.set(3, 28, umb_dk)
    c.hline(1, 3, 29, umb_dk)
    c.set(12, 28, umb_dk); c.set(13, 28, wood[4]); c.set(14, 28, umb_dk)
    c.hline(12, 14, 29, umb_dk)

    # --- Subtle Floor Contact Shadow (y=29..30) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    c.shadow(14, 27, core=False)

    return c.save("jp-ogv2-in-ht-slipper-rack.png")


# =============================================================================
# 8. jp-ogv2-in-ht-ice-machine.png (16x32, 1x2)
# Japanese hotel hallway commercial ice dispenser machine in 3/4 top-down
# =============================================================================
def gen_ht_ice_machine() -> Path:
    c = Canvas(16, 32)
    stl, cw, wht, crm = R["steel"], R["coolwhite"], R["white"], R["cream"]
    gls, grn, kur = R["glass"], R["green"], R["kuro"]

    edge_md = stl[1]  # #30303f smooth dark brushed-steel contour (avoids harsh outline)
    edge_dk = stl[0]  # #1c1c2c grounded base contour

    # --- Visible 3/4 Brushed-Silver & Cream Top Slab (x=1..14, y=3..8 = 6px top depth) ---
    c.hline(2, 13, 3, edge_md)
    for y in range(4, 8):
        c.set(1, y, edge_md)
        c.set(14, y, edge_md)
        for x in range(2, 14):
            if y == 4:
                # Rear top louver vents on cream bezel
                col = stl[3] if x in (5, 7, 9, 11) else (crm[6] if x < 9 else crm[5])
            elif x in (2, 13):
                col = crm[6] if x == 2 else crm[4]
            elif y in (5, 6):
                # Inlaid brushed-stainless top service hatch
                col = wht[6] if (x + y == 9) else (stl[6] if x < 10 else stl[5])
            else:
                col = crm[6] if x < 10 else crm[5]
            c.set(x, y, col)
    # Front 3/4 top bevel catch-light (y=8)
    c.set(1, 8, edge_md); c.hline(2, 9, 8, wht[6]); c.hline(10, 13, 8, cw[5]); c.set(14, 8, edge_md)

    # --- Upper Sleek Brushed-Stainless Front & Glowing Cyan "ICE" Display (y=9..15) ---
    c.set(1, 9, edge_md); c.hline(2, 13, 9, stl[3]); c.set(14, 9, edge_md)
    for y in range(10, 16):
        c.set(1, y, edge_md)
        c.set(14, y, edge_md)
        c.set(2, y, wht[6])
        for x in range(3, 13):
            c.set(x, y, cw[5] if x < 9 else stl[6])
        c.set(13, y, stl[4])

    # Dark display window w/ crisp glowing cyan "ICE" pixel glyph + green ready LED (x=3..12, y=10..14)
    c.rect(3, 10, 12, 14, gls[0])
    # 'I' at x=4
    c.set(4, 11, wht[6]); c.set(4, 12, gls[6]); c.set(4, 13, gls[5])
    # 'C' at x=6..7
    c.set(6, 11, gls[6]); c.set(7, 11, gls[5])
    c.set(6, 12, wht[6])
    c.set(6, 13, gls[6]); c.set(7, 13, gls[5])
    # 'E' at x=9..10
    c.set(9, 11, gls[6]); c.set(10, 11, gls[5])
    c.set(9, 12, gls[6]); c.set(10, 12, gls[5])
    c.set(9, 13, gls[6]); c.set(10, 13, gls[5])
    # Green ready LED dot at x=12, y=12 -> inside bezel at x=11, y=12
    c.set(11, 12, grn[5])

    # --- Recessed Dark Ice-Chute Dispensing Bay & Stainless Drip Grate (y=16..22) ---
    for y in range(16, 23):
        c.set(1, y, edge_md)
        c.set(14, y, edge_md)
        # Cream/silver side cheeks flanking recessed chute bay
        c.set(2, y, crm[6] if y < 20 else crm[5])
        c.set(3, y, cw[4])
        c.set(12, y, cw[3])
        c.set(13, y, stl[4])

    # Deep dark recessed dispensing bay (x=4..11, y=16..20)
    c.rect(4, 16, 11, 20, kur[1])
    c.hline(4, 11, 16, edge_dk)
    # Stainless ice-drop chute nozzle (x=7..8, y=16..17) + cyan push-lever pad (x=7..8, y=18..19)
    c.set(7, 16, wht[6]); c.set(8, 16, stl[5])
    c.set(7, 17, stl[6]); c.set(8, 17, stl[4])
    c.set(7, 18, gls[6]); c.set(8, 18, gls[4])  # illuminated cyan ice-dispense lever
    c.set(7, 19, gls[4]); c.set(8, 19, gls[2])
    # Subtle stainless cup-guide ring on back wall
    c.set(6, 19, stl[2]); c.set(9, 19, stl[2])

    # 3/4 Horizontal Slotted Stainless Drip Grate (x=4..11, y=21..22)
    for x in range(4, 12):
        c.set(x, 21, stl[1] if x % 2 == 1 else wht[6])  # alternating bright bars & dark drain slots
    c.hline(4, 11, 22, stl[5])

    # --- Lower Cream/Silver Compressor Cabinet w/ Vents & Base (y=23..28) ---
    for y in range(23, 27):
        c.set(1, y, edge_md)
        c.set(14, y, edge_md)
        c.set(2, y, crm[6])
        for x in range(3, 13):
            c.set(x, y, crm[5] if x < 9 else cw[4])
        c.set(13, y, cw[3])
    # Neat horizontal compressor cooling louvers (y=24 & y=26)
    c.hline(4, 11, 24, stl[3])
    c.hline(4, 11, 26, stl[3])

    # Recessed dark-steel kickplate & leveling feet (y=27..28)
    c.set(1, 27, edge_dk); c.hline(2, 13, 27, stl[2]); c.set(14, 27, edge_dk)
    c.hline(1, 14, 28, edge_dk)

    # --- Grounded Floor Shadow (y=29..30 + right cast x=14) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(24, 29):
        c.shadow(14, y, core=(y >= 26))

    return c.save("jp-ogv2-in-ht-ice-machine.png")


# =============================================================================
# 9. jp-ogv2-in-fridge.png (16x32, 1x2)
# Japanese apartment home two-door refrigerator in 3/4 top-down
# =============================================================================
def gen_fridge() -> Path:
    c = Canvas(16, 32)
    wht, crm, cw, stl = R["white"], R["cream"], R["coolwhite"], R["steel"]
    ced, wood = R["cedar"], R["wood"]
    red, yel, tel, kur = R["red"], R["yellow"], R["teal"], R["kuro"]

    cont_lt = cw[0]   # #5c6480 soft slate-silver contour for pale enamel (avoids harsh outline)
    cont_dk = stl[1]  # #30303f grounded lower steel contour

    # --- Visible 3/4 Pale-Cream & Silver Heat-Resistant Top Surface (x=1..14, y=3..8 = 6px top) ---
    c.hline(2, 13, 3, cont_lt)
    for y in range(4, 8):
        c.set(1, y, cont_lt)
        c.set(14, y, cont_lt)
        for x in range(2, 14):
            if y == 4:
                col = wht[6] if x < 10 else crm[6]
            elif y == 7:
                col = wht[6] if x < 10 else crm[6]
            else:
                col = crm[6] if x < 9 else cw[5]
            c.set(x, y, col)
    # Gently rounded front top crown bevel (y=8)
    c.set(1, 8, cont_lt); c.hline(2, 10, 8, wht[6]); c.hline(11, 13, 8, crm[5]); c.set(14, 8, cont_lt)

    # Small Wooden Tissue/Breakfast Box resting on Top Surface (x=4..9, y=2..6)
    c.hline(5, 10, 6, crm[3])  # soft contact shadow on pale fridge top
    c.hline(4, 9, 2, wood[2])
    c.hline(4, 9, 3, ced[6])   # 3/4 top of wooden box
    c.set(6, 2, wht[6]); c.set(7, 2, cw[5])  # crisp white tissue puff peeking from top!
    c.hline(4, 9, 4, ced[5])   # wooden box front face
    c.hline(4, 9, 5, wood[5])

    # --- Upper Refrigerator Door w/ Recessed Silver Handle & Cute Magnets (y=9..19) ---
    c.set(1, 9, cont_lt); c.hline(2, 13, 9, cw[3]); c.set(14, 9, cont_lt)
    for y in range(10, 19):
        c.set(1, y, cont_lt)
        c.set(14, y, stl[2])
        c.set(2, y, wht[6])
        for x in range(3, 12):
            c.set(x, y, crm[6] if x < 9 else wht[5])
        c.set(12, y, crm[5])
        c.set(13, y, cw[3])

    # Subtle Magnet Accents & Pinned Memo Note on Upper Door:
    # White shopping memo (x=5..6, y=12..13) held by tiny red apple magnet (5, 11)
    c.set(5, 11, red[4])
    c.set(5, 12, wht[6]); c.set(6, 12, wht[6])
    c.set(5, 13, cw[4]); c.set(6, 13, wht[6])
    # Tiny golden-yellow magnet (9, 11) & teal magnet (9, 14)
    c.set(9, 11, yel[5])
    c.set(9, 14, tel[4])

    # Recessed Brushed-Silver Handle Pocket + Door Gasket Seam (y=19..20)
    c.set(1, 19, cont_lt); c.set(2, 19, wht[6])
    c.hline(3, 9, 19, stl[3])    # recessed silver upper-door grip pocket
    c.hline(10, 12, 19, crm[5]); c.set(13, 19, cw[3]); c.set(14, 19, stl[2])

    c.set(1, 20, cont_dk); c.hline(2, 13, 20, cw[1]); c.set(14, 20, cont_dk)  # door gasket seam

    # --- Lower Freezer Door w/ Recessed Silver Handle Pocket (y=21..27) ---
    c.set(1, 21, cont_lt); c.set(2, 21, wht[6])
    c.hline(3, 9, 21, stl[5])    # brushed-silver lower freezer handle lip
    c.hline(10, 12, 21, wht[6]); c.set(13, 21, cw[4]); c.set(14, 21, stl[2])

    for y in range(22, 28):
        c.set(1, y, cont_lt if y < 26 else cont_dk)
        c.set(14, y, stl[2] if y < 26 else cont_dk)
        c.set(2, y, wht[6] if y < 26 else crm[6])
        for x in range(3, 12):
            c.set(x, y, crm[6] if x < 9 else wht[5])
        c.set(12, y, crm[5])
        c.set(13, y, cw[3])

    # Dark slate base kickplate & leveling feet (y=28)
    c.hline(1, 14, 28, cont_dk)
    c.set(2, 28, kur[1]); c.set(13, 28, kur[1])

    # --- Grounded Floor Shadow (y=29..30 + right cast x=14) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(24, 29):
        c.shadow(14, y, core=(y >= 26))

    return c.save("jp-ogv2-in-fridge.png")


# =============================================================================
# 10. jp-ogv2-in-washing-machine.png (16x16, 1x1)
# Compact Japanese top-load apartment washing machine in 3/4 top-down
# =============================================================================
def gen_washing_machine() -> Path:
    c = Canvas(16, 16)
    wht, cw, stl = R["white"], R["coolwhite"], R["steel"]
    gls, blu, org, tel = R["glass"], R["blue"], R["orange"], R["teal"]

    cont_lt = cw[0]   # #5c6480 soft slate contour for white enamel
    cont_dk = stl[1]  # #30303f grounded base contour

    # --- Wide White Enameled Top Deck + Rear Control Strip + Smoked-Blue Flip Lid (y=1..8 = 8px!) ---
    c.hline(2, 13, 1, cont_lt)

    # Rear tactile Japanese control-button strip (x=2..13, y=2..3)
    c.set(1, 2, cont_lt); c.set(14, 2, cont_lt)
    c.set(2, 2, wht[6]); c.hline(3, 12, 2, cw[4]); c.set(13, 2, cw[3])
    # Colorful tactile buttons: orange start/power, blue water-level, teal course, cyan LED window
    c.set(4, 2, org[4])
    c.set(6, 2, blu[4])
    c.set(8, 2, tel[4])
    c.set(10, 2, gls[0]); c.set(11, 2, gls[5])

    c.set(1, 3, cont_lt); c.set(2, 3, wht[6]); c.hline(3, 12, 3, cw[3]); c.set(13, 3, cw[4]); c.set(14, 3, cont_lt)

    # White enameled top surround + Translucent Smoked-Blue Flip-Lid Window (x=4..11, y=4..7)
    for y in range(4, 8):
        c.set(1, y, cont_lt)
        c.set(14, y, cont_lt)
        c.set(2, y, wht[6]); c.set(3, y, wht[6])
        c.set(12, y, cw[5]); c.set(13, y, cw[4])

    for y in range(4, 8):
        for x in range(4, 12):
            if y == 5:
                # Bi-fold flip-lid center crease
                col = gls[2] if x > 5 else gls[4]
            elif (x, y) == (5, 4):
                col = wht[6]  # crisp glossy acrylic specular glint
            elif (x, y) in ((6, 4), (5, 6)):
                col = gls[6]
            elif x in (4, 11) or y == 4:
                col = gls[3]
            else:
                col = gls[4] if x < 9 else gls[3]
            c.set(x, y, col)
    # Front flip-lid recessed handle tab (x=7..8, y=7)
    c.set(7, 7, wht[6]); c.set(8, 7, cw[5])

    # Rounded white enameled front top rim (y=8)
    c.set(1, 8, cont_lt); c.hline(2, 10, 8, wht[6]); c.hline(11, 13, 8, cw[5]); c.set(14, 8, cont_lt)

    # --- Clean White Enamel Front Cabinet & Base (x=1..14, y=9..14) ---
    c.set(1, 9, cont_lt); c.hline(2, 13, 9, cw[3]); c.set(14, 9, stl[2])
    for y in range(10, 14):
        c.set(1, y, cont_lt)
        c.set(14, y, stl[2])
        c.set(2, y, wht[6])  # sunlit left cylinder corner
        c.set(3, y, cw[5] if y in (11, 12) else wht[6])  # stamped anti-vibration rib
        for x in range(4, 11):
            c.set(x, y, wht[6] if x < 8 else wht[5])
        c.set(11, y, cw[5])
        c.set(12, y, cw[3] if y in (11, 12) else cw[4])  # right stamped side rib
        c.set(13, y, cw[3])

    # Tiny grey drain-hose collar peeking at lower-right (14, 13) + dark base (y=14)
    c.set(14, 13, stl[3])
    c.hline(1, 14, 14, cont_dk)
    c.set(2, 14, stl[0]); c.set(13, 14, stl[0])

    # --- Grounded Floor Shadow (y=15 + right cast x=15) ---
    for x in range(2, 15):
        c.shadow(x, 15, core=(3 <= x <= 13))
    c.shadow(15, 13, core=False)
    c.shadow(15, 14, core=False)

    return c.save("jp-ogv2-in-washing-machine.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    funcs = [
        gen_butsudan,
        gen_chigaidana,
        gen_old_tansu,
        gen_tansu,
        gen_engawa_chairs,
        gen_ht_front,
        gen_ht_slipper_rack,
        gen_ht_ice_machine,
        gen_fridge,
        gen_washing_machine,
    ]
    for fn in funcs:
        out = fn()
        with Image.open(out) as im:
            print(f"Generated {out.name}: {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
