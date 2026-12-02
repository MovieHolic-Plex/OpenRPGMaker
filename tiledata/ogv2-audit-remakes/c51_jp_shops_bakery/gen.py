#!/usr/bin/env python3
"""1-pass object-gen-v2 pixel-art generator for c51_jp_shops_bakery.

Authors 9 `jp_city` Japanese bakery, barbershop, bookstore, pharmacy, ramen
ticket-machine & convenience-store ATM remake sprites (16px-grid 3/4 top-down):
  1. jp-ogv2-in-sh-barber-chair-e.png (16x32, 1x2) - Retro barbershop swivel leather chair (east)
  2. jp-ogv2-in-sh-bread-shelf.png    (32x32, 2x2) - Neighborhood bakery wooden bread display rack
  3. jp-ogv2-in-sh-oven.png           (16x32, 1x2) - Commercial stacked stainless deck oven
  4. jp-ogv2-in-sh-proof-rack.png     (16x32, 1x2) - Wheeled stainless proofing/cooling bun-pan rack
  5. jp-ogv2-in-sh-returns-shelf.png  (16x32, 1x2) - Bookstore backroom wooden return-stock shelf
  6. jp-ogv2-in-sh-stock-shelf.png    (16x32, 1x2) - Pharmacy/drugstore back-stock medicine cabinet
  7. jp-ogv2-in-fd-fridge.png         (16x32, 1x2) - Commercial upright stainless kitchen fridge
  8. jp-ogv2-in-fd-ticket-machine.png (16x32, 1x2) - Ramen/gyudon meal-ticket vending machine (shokkenki)
  9. jp-ogv2-in-cv-atm.png            (16x32, 1x2) - Japanese konbini compact banking ATM kiosk

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0/255 (`av=0`), material-tinted contours, visible 3/4 top planes,
and ZERO `#000000`.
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


def load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in palette ramp {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


RAMPS = load_ramps(PALETTE_PATH)


class Canvas:
    """Bounds-checked RGBA pixel canvas drawing exclusively from fable-city ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        arr = RAMPS[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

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
        """Opaque 2-tone ground contact shadow only on transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = self.c("ink", 0) if core else self.c("asphalt", 0)

    def shadow_cabinet_16(self) -> None:
        """Grounded 2-tone bottom-right cast shadow for 16x32 upright units."""
        for x in range(2, 15):
            self.shadow(x, 29, core=(3 <= x <= 13))
            self.shadow(x, 30, core=(3 <= x <= 13))
        for x in range(3, 14):
            self.shadow(x, 31, core=False)
        for y in range(26, 31):
            self.shadow(14, y, core=(y >= 28))
            if y >= 28:
                self.shadow(15, y, core=False)

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-sh-barber-chair-e.png (16x32)
# Classic Japanese retro barbershop swivel leather chair facing RIGHT (east)
# =============================================================================
def gen_barber_chair_east() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded elliptical floor shadow under pedestal & east footrest
    for x in range(3, 13):
        cv.shadow(x, 29, core=(4 <= x <= 11))
    for x in range(4, 12):
        cv.shadow(x, 30, core=False)
    # Shadow under projecting east chrome footrest
    for x in range(11, 16):
        cv.shadow(x, 27, core=(12 <= x <= 14))
    for x in range(12, 16):
        cv.shadow(x, 28, core=False)

    # 2. Heavy Circular Chrome Pedestal Base & Hydraulic Column (x=3..11, y=21..29)
    # Outer elliptical base rim (3/4 top-down disc, y=25..29)
    cv.hline(5, 9, 25, c("steel", 4))
    cv.hline(4, 10, 26, c("white", 6))          # gleaming NW chrome ring highlight
    cv.hline(7, 10, 26, c("coolwhite", 4))
    cv.rect(3, 27, 11, 28, c("steel", 3))
    cv.hline(4, 7, 27, c("steel", 5))           # brushed chrome dome sheen
    cv.hline(8, 10, 27, c("steel", 2))
    cv.set(3, 27, c("steel", 1))
    cv.set(11, 27, c("kuro", 1))
    cv.set(3, 28, c("kuro", 0))
    cv.hline(4, 10, 28, c("steel", 1))
    cv.set(11, 28, c("kuro", 0))
    cv.hline(5, 9, 29, c("kuro", 0))

    # Central hydraulic chrome cylinder & foot-pump lever (x=2..8, y=21..26)
    cv.rect(6, 21, 8, 26, c("steel", 3))
    cv.vline(6, 21, 26, c("white", 6))          # bright cylinder specular highlight
    cv.vline(8, 21, 26, c("steel", 1))
    # West hydraulic pump pedal bar sticking out left (x=2..5, y=23..24)
    cv.hline(3, 5, 23, c("steel", 5))
    cv.set(2, 23, c("kuro", 2))                 # rubber pedal tip
    cv.set(2, 24, c("kuro", 0))
    cv.hline(3, 5, 24, c("steel", 1))

    # 3. Far (North) Chrome Armrest Rail (visible in 3/4 behind/above seat, x=5..11, y=11..14)
    cv.hline(5, 10, 11, c("maple", 1))
    cv.hline(5, 10, 12, c("maple", 4))          # oxblood padded armrest top
    cv.set(11, 12, c("white", 6))               # curved chrome knuckle tip
    cv.hline(6, 11, 13, c("steel", 4))
    cv.vline(10, 13, 15, c("steel", 3))

    # 4. Angled Headrest & Reclined Backrest Showing 3/4 Top Cushion Depth (x=1..6, y=3..18)
    # Adjustable cushioned headrest (x=2..6, y=3..7) — clearly shows 3/4 top thickness
    cv.hline(3, 5, 3, c("maple", 0))
    cv.hline(2, 5, 4, c("red", 4))              # sunlit 3/4 top plane of headrest!
    cv.set(2, 4, c("maple", 0))
    cv.set(6, 4, c("maple", 1))
    cv.rect(3, 5, 5, 6, c("maple", 4))          # east-facing headrest cushion face
    cv.set(5, 5, c("red", 4))
    cv.vline(2, 5, 6, c("steel", 5))            # chrome rear headrest shell
    cv.vline(1, 5, 6, c("steel", 1))
    cv.set(6, 5, c("maple", 1))
    cv.set(6, 6, c("maple", 0))
    cv.hline(2, 5, 7, c("maple", 0))
    # Twin gleaming chrome headrest posts (y=8)
    cv.set(3, 8, c("white", 6))
    cv.set(4, 8, c("kuro", 1))
    cv.set(5, 8, c("steel", 4))

    # Reclined backrest (x=1..6, y=9..18) — wide 3/4 top shoulder rim + tufted oxblood face
    cv.hline(2, 5, 9, c("maple", 0))
    cv.hline(2, 5, 10, c("red", 4))             # sunlit 3/4 top edge of backrest!
    cv.set(3, 10, c("ee9a6a" if False else "red", 5))
    cv.set(6, 10, c("maple", 1))
    for y in range(11, 18):
        x_back = 1 if y <= 15 else 2
        cv.set(x_back, y, c("steel", 1))        # outer rear contour
        cv.set(x_back + 1, y, c("steel", 5) if y <= 14 else c("steel", 3))  # chrome rear shell!
        # Thick 3/4 oxblood leather cushion facing east (x=x_back+2 .. 6)
        for x in range(x_back + 2, 7):
            if x == 6:
                col = c("maple", 2) if y in (12, 15) else c("maple", 3)
            elif (x + y) % 3 == 0:
                col = c("maple", 2)             # diamond button-tufting dimple
            else:
                col = c("maple", 4) if y <= 14 else c("maple", 3)
            cv.set(x, y, col)
    cv.set(4, 11, c("red", 4))                  # warm leather sheen on upper cushion
    cv.set(5, 12, c("red", 4))

    # 5. Broad 3/4 Upholstered Oxblood Leather Seat Cushion (x=4..12, y=14..21)
    # Shows unmistakable 5px-deep horizontal top cushion plane (y=15..19) + front apron (y=20..21)
    cv.hline(5, 11, 14, c("maple", 1))
    for y in range(15, 20):
        cv.set(4, y, c("maple", 0))
        cv.set(12, y, c("maple", 0))
        for x in range(5, 12):
            if y == 15:
                col = c("red", 4) if x <= 9 else c("maple", 4)
            elif y == 16 and x in (6, 7, 8):
                col = c("red", 4)               # plush leather crown highlight
            elif y == 17 and x in (7, 9):
                col = c("maple", 2)             # seat cushion button tuft
            elif x == 11:
                col = c("red", 4) if y <= 17 else c("maple", 4)  # rolled front knee bolster
            else:
                col = c("maple", 3) if y <= 18 else c("maple", 2)
            cv.set(x, y, col)
    # Vertical side/south bolster thickness of seat + chrome frame apron (y=20..21)
    cv.hline(4, 11, 20, c("maple", 1))
    cv.hline(5, 11, 21, c("steel", 4))          # chrome under-seat frame rim
    cv.set(4, 21, c("kuro", 1))
    cv.set(12, 20, c("maple", 0))

    # 6. Near (South) Gleaming Chrome Armrest in Foreground (x=4..11, y=16..20)
    # Padded burgundy top cap + bright white-chrome sweeping arm rail & vertical post
    cv.hline(5, 9, 16, c("red", 4))             # sunlit padded armrest top
    cv.hline(4, 10, 17, c("white", 6))          # gleaming chrome rail top!
    cv.set(11, 17, c("coolwhite", 5))
    cv.hline(4, 10, 18, c("steel", 3))          # underside of chrome arm rail
    cv.vline(10, 18, 20, c("steel", 5))         # front vertical chrome arm support
    cv.vline(11, 18, 20, c("steel", 1))

    # 7. Projecting East Chrome Leg-Rest & Gridded Footrest Plate (x=11..15, y=19..26)
    # Angled padded calf pad (x=11..13, y=19..22)
    cv.set(12, 19, c("maple", 4))
    cv.set(12, 20, c("maple", 3))
    cv.set(13, 20, c("maple", 1))
    cv.set(12, 21, c("steel", 4))
    cv.set(13, 21, c("steel", 5))
    cv.set(12, 22, c("steel", 2))
    cv.set(13, 22, c("white", 6))

    # Wide 3/4 horizontal chrome footrest platform (x=11..15, y=23..26)
    cv.hline(12, 14, 23, c("white", 6))         # sunlit top footrest rim
    cv.set(11, 23, c("steel", 2))
    cv.set(15, 23, c("steel", 3))
    # Louvered cast-aluminum barber footrest tread (y=24..25)
    cv.set(11, 24, c("steel", 1))
    cv.set(12, 24, c("coolwhite", 5))
    cv.set(13, 24, c("kuro", 1))                # tread slot
    cv.set(14, 24, c("steel", 5))
    cv.set(15, 24, c("steel", 1))

    cv.set(11, 25, c("kuro", 0))
    cv.hline(12, 14, 25, c("steel", 4))
    cv.set(13, 25, c("steel", 2))
    cv.set(15, 25, c("kuro", 0))
    cv.hline(12, 14, 26, c("kuro", 0))          # front thickness of footrest plate

    return cv.save("jp-ogv2-in-sh-barber-chair-e.png")


# =============================================================================
# 2. jp-ogv2-in-sh-bread-shelf.png (32x32)
# Neighborhood Japanese bakery (panya) wooden bread display rack
# =============================================================================
def gen_bread_shelf() -> Path:
    cv = Canvas(32, 32)
    c = cv.c

    # 1. Grounded 2-tone contact shadow (y=29..31 + right x=29..30)
    for x in range(3, 30):
        cv.shadow(x, 29, core=(4 <= x <= 28))
        cv.shadow(x, 30, core=(5 <= x <= 27))
    for x in range(4, 29):
        cv.shadow(x, 31, core=False)
    for y in range(21, 30):
        cv.shadow(29, y, core=(y >= 25))
        if y >= 26:
            cv.shadow(30, y, core=False)

    # 2. Sunlit Warm-Oak 3/4 Top Shelf Plane (x=2..28, y=3..9, 7px deep!)
    cv.hline(3, 27, 3, c("darkwood", 0))
    for y in range(4, 9):
        cv.set(2, y, c("darkwood", 0))
        cv.set(28, y, c("darkwood", 0))
        for x in range(3, 28):
            if y == 4:
                col = c("cedar", 6) if x < 19 else c("cedar", 5)
            elif y == 6:
                col = c("floorwood", 4) if x < 18 else c("wood", 4)  # oak plank seam
            elif y == 8:
                col = c("cedar", 6) if x < 21 else c("cedar", 5)     # sunlit front bullnose
            else:
                col = c("cedar", 5) if x < 18 else c("floorwood", 4)
            cv.set(x, y, col)
    cv.hline(2, 28, 9, c("darkwood", 0))

    # 3/4 Right Warm-Oak Side Cheek (x=28..29, y=5..28)
    cv.vline(28, 9, 28, c("wood", 4))
    cv.vline(29, 5, 28, c("darkwood", 0))

    # --- Top Shelf Props (y=1..7): Baguette Basket, Specials Stand & Tray Stack ---
    # Prop A: Woven Rattan Basket Overflowing w/ Crusty Golden Baguettes (x=4..11, y=1..7)
    cv.hline(5, 11, 7, c("wood", 3))            # basket shadow on oak top
    # Diagonal golden French baguettes sticking up (y=1..4)
    cv.set(5, 2, c("orange", 4)); cv.set(6, 1, c("yellow", 5)); cv.set(6, 2, c("cream", 6))
    cv.set(8, 1, c("orange", 4)); cv.set(8, 2, c("yellow", 5)); cv.set(9, 2, c("cream", 6))
    cv.hline(5, 10, 3, c("orange", 4))
    cv.set(6, 3, c("cream", 6))                 # diagonal baguette score slash
    cv.set(9, 3, c("yellow", 5))
    # Woven rattan basket body (x=4..10, y=4..6)
    cv.hline(4, 10, 4, c("straw", 5))
    for bx in range(4, 11):
        cv.set(bx, 5, c("straw", 4) if bx % 2 == 0 else c("cedar", 4))
        cv.set(bx, 6, c("straw", 3) if bx % 2 == 1 else c("wood", 3))

    # Prop B: Mini Wooden Bakery Blackboard Sign "焼きたて" (x=13..18, y=2..7)
    cv.hline(14, 18, 7, c("wood", 3))
    cv.rect(13, 2, 18, 6, c("wood", 3))         # oak sign frame
    cv.hline(13, 18, 2, c("cedar", 6))
    cv.rect(14, 3, 17, 5, c("kuro", 1))         # dark chalkboard slate
    cv.set(14, 3, c("yellow", 5))               # warm chalk lettering pips
    cv.set(16, 3, c("cream", 6))
    cv.set(15, 4, c("orange", 4))
    cv.set(17, 4, c("cream", 6))
    cv.hline(14, 16, 5, c("pink", 4))

    # Prop C: Customer Wooden Bread Trays & Silver Tongs on Right (x=20..26, y=3..7)
    cv.hline(20, 26, 7, c("wood", 3))
    cv.rect(20, 4, 25, 6, c("floorwood", 4))
    cv.hline(20, 25, 4, c("cedar", 6))          # top tray rim
    cv.hline(21, 24, 5, c("cream", 6))          # parchment liner sheet
    cv.hline(20, 25, 6, c("wood", 2))           # stacked lower tray edge
    # Stainless bread tongs resting on tray (x=23..26, y=3..4)
    cv.hline(23, 25, 3, c("white", 6))
    cv.set(26, 4, c("steel", 4))

    # 3. Warm Backlit Oak Display Frame & 2 Recessed Tilted Pastry Tiers (y=10..28)
    cv.vline(2, 10, 28, c("darkwood", 0))
    cv.vline(3, 10, 27, c("cedar", 5))
    cv.vline(27, 10, 27, c("cedar", 4))

    # Warm golden bakery LED strip under each shelf brow (y=10 and y=19)
    for sy0, sy1 in ((10, 16), (19, 25)):
        cv.hline(4, 26, sy0, c("yellow", 5))
        cv.rect(4, sy0 + 1, 26, sy1, c("wood", 2))

    # Helper to paint a 3/4 tilted woven wicker bread basket (7px wide)
    def paint_basket(bx0: int, bx1: int, y_top: int, y_bot: int) -> None:
        cv.hline(bx0, bx1, y_top, c("straw", 3))
        cv.rect(bx0, y_top + 1, bx1, y_bot - 1, c("cream", 5))  # linen/parchment cloth
        # Woven wicker front lip
        for x in range(bx0, bx1 + 1):
            cv.set(x, y_bot, c("straw", 5) if (x + y_bot) % 2 == 0 else c("cedar", 4))
        cv.vline(bx0, y_top + 1, y_bot, c("straw", 4))
        cv.vline(bx1, y_top + 1, y_bot, c("straw", 2))

    # --- TIER 1 (y=11..16): Melon-Pan, Croissants & Curry-Pan ---
    # Basket 1 (x=4..10): Golden Lattice Melon-Pan (4 plump rounds)
    paint_basket(4, 10, 11, 16)
    for mx, my in ((5, 12), (8, 12), (5, 14), (8, 14)):
        cv.rect(mx, my, mx + 1, my + 1, c("yellow", 5))
        cv.set(mx, my, c("cream", 6))           # sugary cookie crust highlight
        cv.set(mx + 1, my + 1, c("orange", 4))  # golden baked lattice edge

    # Basket 2 (x=12..18): Flaky Buttery Croissants
    paint_basket(12, 18, 11, 16)
    for cx, cy in ((13, 12), (16, 12), (13, 14), (16, 14)):
        cv.set(cx, cy, c("yellow", 5))          # golden flaky center
        cv.set(cx + 1, cy, c("orange", 4))
        cv.set(cx, cy + 1, c("orange", 4))
        cv.set(cx + 1, cy + 1, c("cha", 5))     # toasted crescent horn

    # Basket 3 (x=20..26): Crispy Curry-Pan & Sesame Anpan
    paint_basket(20, 26, 11, 16)
    for px, py, sesame in ((21, 12, False), (24, 12, True), (21, 14, True), (24, 14, False)):
        cv.rect(px, py, px + 1, py + 1, c("orange", 4))
        cv.set(px, py, c("yellow", 4))          # crispy panko / glaze highlight
        if sesame:
            cv.set(px + 1, py, c("darkwood", 1))  # black goma sesame center on anpan!
        else:
            cv.set(px + 1, py + 1, c("cha", 4))

    # Middle Oak Shelf Rail (y=17..18) + 3 Crisp Cream Price Tags!
    cv.hline(3, 27, 17, c("cedar", 5))
    cv.hline(3, 27, 18, c("darkwood", 0))
    for tx in (6, 14, 22):
        cv.hline(tx, tx + 2, 17, c("white", 6))
        cv.hline(tx, tx + 2, 18, c("cream", 5))
        cv.set(tx + 1, 17, c("red", 3))         # tiny red bakery price mark

    # --- TIER 2 (y=20..25): Fluffy Shokupan Loaves, Choco-Cornet/Danish & Mini Baguettes ---
    # Basket 1 (x=4..10): Square & Mountain-Top Shokupan (Japanese milk bread loaves)
    paint_basket(4, 10, 20, 25)
    for lx in (5, 8):
        cv.hline(lx, lx + 1, 21, c("cha", 5))   # golden-brown baked top crust
        cv.rect(lx, 22, lx + 1, 24, c("white", 6))  # snowy-white fluffy milk crumb face!
        cv.set(lx + 1, 24, c("cream", 5))

    # Basket 2 (x=12..18): Choco-Cornet & Strawberry Fruit Danish
    paint_basket(12, 18, 20, 25)
    # Choco-cornets on left (x=13..14)
    cv.set(13, 21, c("darkwood", 1))            # glossy chocolate custard fill
    cv.set(14, 21, c("orange", 4))
    cv.set(13, 22, c("yellow", 5))
    cv.set(14, 22, c("cha", 5))
    cv.set(13, 23, c("darkwood", 1))
    cv.set(14, 23, c("orange", 4))
    # Berry & custard danishes on right (x=16..17)
    cv.rect(16, 21, 17, 22, c("cream", 6))
    cv.set(16, 21, c("red", 4))                 # ruby strawberry glaze
    cv.rect(16, 23, 17, 24, c("yellow", 5))
    cv.set(17, 23, c("orange", 4))

    # Basket 3 (x=20..26): Golden Baguettes & Wheat Epi Rolls
    paint_basket(20, 26, 20, 25)
    for bx in (21, 23, 25):
        cv.vline(bx, 21, 24, c("orange", 4))
        cv.set(bx, 21, c("yellow", 5))
        cv.set(bx, 23, c("cream", 6))           # flour-dusted score mark

    # Lower Shelf Rail, Price Tags & Sturdy Warm-Oak Base Plinth (y=26..29)
    cv.hline(3, 27, 26, c("cedar", 5))
    for tx in (6, 14, 22):
        cv.hline(tx, tx + 2, 26, c("white", 6))
        cv.set(tx + 1, 26, c("ink", 1))
    cv.hline(3, 27, 27, c("floorwood", 3))
    cv.hline(2, 28, 28, c("darkwood", 0))
    # Sturdy oak corner feet (y=29)
    cv.hline(3, 6, 29, c("darkwood", 0))
    cv.hline(24, 27, 29, c("darkwood", 0))

    return cv.save("jp-ogv2-in-sh-bread-shelf.png")


# =============================================================================
# 3. jp-ogv2-in-sh-oven.png (16x32)
# Commercial bakery stacked stainless-steel deck oven
# =============================================================================
def gen_bakery_oven() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_cabinet_16()

    # 2. Outer Stainless Contour & 3/4 Right Side Return (x=1..13, y=1..29)
    cv.hline(2, 11, 2, c("steel", 1))
    cv.set(12, 3, c("steel", 1))
    cv.vline(1, 3, 28, c("kuro", 0))
    cv.vline(13, 4, 28, c("kuro", 0))
    cv.vline(12, 4, 27, c("steel", 2))          # 3/4 right brushed-steel return wall
    cv.set(12, 15, c("kuro", 1))                # modular deck join seam on side
    cv.set(12, 22, c("kuro", 1))

    # 3. Visible 3/4 Metallic Top Slab + Exhaust Collar & Hood Lip (y=1..8)
    # Rooftop cylindrical stainless steam/flue exhaust stub (x=5..8, y=1..3)
    cv.hline(5, 8, 1, c("steel", 2))
    cv.hline(5, 8, 2, c("white", 6))
    cv.set(8, 2, c("steel", 3))
    cv.hline(5, 8, 3, c("kuro", 1))

    # Deep 3/4 brushed-steel top slab (x=2..11, y=3..6)
    cv.rect(2, 3, 11, 6, c("steel", 4))
    cv.hline(2, 4, 3, c("coolwhite", 5))
    cv.hline(9, 11, 3, c("steel", 5))
    cv.vline(2, 3, 6, c("white", 6))            # sunlit NW steel bevel
    cv.vline(11, 3, 6, c("steel", 3))
    # Heat-dissipation louver slots on top right (x=8..10, y=4..5)
    cv.hline(8, 10, 4, c("steel", 2))
    cv.hline(8, 10, 5, c("steel", 5))

    # Projecting front exhaust canopy hood lip & dark baffle shadow (y=7..8)
    cv.hline(1, 11, 7, c("white", 6))           # gleaming stainless hood lip!
    cv.hline(9, 11, 7, c("coolwhite", 5))
    cv.set(12, 7, c("steel", 3))
    cv.hline(2, 11, 8, c("kuro", 1))            # under-hood vapor baffle recess
    cv.set(4, 8, c("orange", 4))                # warm halogen hood status indicator

    # Helper to draw one commercial baking deck (y0..y0+6)
    def paint_deck(y0: int, loaves: list[tuple[int, str]]) -> None:
        # Brushed stainless deck face (x=2..9)
        cv.rect(2, y0, 9, y0 + 6, c("steel", 4))
        cv.hline(2, 9, y0, c("steel", 5))
        cv.vline(2, y0, y0 + 6, c("coolwhite", 5))

        # Twin-pane glowing warm-amber horizontal glass baking window (x=3..8, y=y0+1..y0+3)
        cv.rect(3, y0 + 1, 8, y0 + 3, c("orange", 3))
        cv.hline(3, 8, y0 + 1, c("yellow", 5))  # bright halogen oven ceiling glow!
        cv.hline(3, 8, y0 + 2, c("orange", 4))
        # Crusty golden loaves visible baking inside on hearth stone!
        for lx, style in loaves:
            if style == "boule":
                cv.hline(lx, lx + 1, y0 + 2, c("cream", 6))   # flour-scored boule crest
                cv.hline(lx, lx + 1, y0 + 3, c("cha", 4))     # crusty golden-brown base
                cv.set(lx, y0 + 3, c("orange", 4))
            else:
                cv.set(lx, y0 + 2, c("yellow", 5))
                cv.set(lx, y0 + 3, c("cha", 4))
        # Hearth stone sill & wide tubular stainless oven door handle (y=y0+4..y0+5)
        cv.hline(3, 8, y0 + 4, c("kuro", 1))
        cv.hline(3, 8, y0 + 5, c("white", 6))   # gleaming horizontal chrome bar
        cv.set(8, y0 + 5, c("steel", 4))
        cv.hline(2, 9, y0 + 6, c("steel", 2))

        # Right Side Control Panel: LED Temp Readout & Dials (x=10..11, y=y0..y0+6)
        cv.rect(10, y0, 11, y0 + 6, c("kuro", 1))
        cv.set(10, y0 + 1, c("red", 4))         # 220°C glowing red/amber LED digits
        cv.set(11, y0 + 1, c("orange", 5))
        cv.set(10, y0 + 3, c("white", 6))       # top thermostat dial
        cv.set(11, y0 + 3, c("steel", 4))
        cv.set(10, y0 + 5, c("coolwhite", 5))   # bottom heat / steam switch
        cv.set(11, y0 + 5, c("green", 4))

    # 4. Upper Baking Deck (y=9..15) & Lower Baking Deck (y=16..22)
    paint_deck(9, [(4, "boule"), (7, "boule")])
    paint_deck(16, [(4, "roll"), (6, "boule"), (8, "roll")])

    # 5. Lower Open Sheet-Pan Storage Rack & Heavy Legs (y=23..29)
    cv.vline(2, 23, 29, c("steel", 5))
    cv.vline(11, 23, 29, c("steel", 3))
    cv.rect(3, 23, 10, 27, c("kuro", 0))        # dark recessed under-oven pan bay
    # Stacked aluminum baking sheets & wooden baker's peel handle inside rack!
    cv.hline(3, 9, 24, c("steel", 5))           # upper sheet pan rim
    cv.hline(4, 8, 25, c("cedar", 5))           # warm wooden baker's peel blade!
    cv.hline(3, 10, 26, c("coolwhite", 4))      # lower stacked sheet pans
    cv.hline(3, 10, 27, c("steel", 3))
    # Bottom frame apron & sturdy commercial oven legs (y=28..29)
    cv.hline(2, 12, 28, c("steel", 2))
    cv.hline(1, 3, 29, c("kuro", 0))
    cv.hline(10, 13, 29, c("kuro", 0))

    return cv.save("jp-ogv2-in-sh-oven.png")


# =============================================================================
# 4. jp-ogv2-in-sh-proof-rack.png (16x32)
# Bakery wheeled stainless-steel proofing/cooling bun-pan rack
# =============================================================================
def gen_proof_rack() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow under open wheeled rack
    for x in range(2, 15):
        cv.shadow(x, 29, core=(3 <= x <= 13))
        cv.shadow(x, 30, core=False)
    cv.shadow(14, 28, core=True)
    cv.shadow(15, 28, core=False)
    cv.shadow(15, 29, core=False)

    # 2. Open Tubular Stainless Frame Uprights (front x=2,11; rear 3/4 depth x=4,13)
    cv.vline(4, 7, 25, c("steel", 2))           # rear-left steel upright peeking inside
    cv.vline(13, 4, 26, c("steel", 1))          # rear-right 3/4 depth upright contour
    cv.vline(12, 4, 26, c("steel", 3))          # 3/4 right channel slide frame

    # 3. Clearly Visible 3/4 Top Aluminum Bun-Pan Tray w/ Pale Rising Dough Rounds (y=2..7)
    cv.hline(3, 11, 2, c("steel", 1))
    cv.set(12, 3, c("steel", 1))
    # Parchment-lined top aluminum tray bed (x=3..11, y=3..6)
    cv.rect(3, 3, 11, 6, c("cream", 4))
    cv.vline(2, 3, 7, c("white", 6))            # gleaming left aluminum tray lip
    cv.hline(3, 10, 3, c("coolwhite", 5))       # rear aluminum tray rim
    cv.vline(11, 3, 7, c("steel", 4))
    # 6 plump pale rising dough rounds arranged in 2x3 grid on top tray!
    for dx in (4, 7, 9):
        for dy in (4, 6):
            cv.set(dx, dy - 1 if dy == 6 else dy, c("white", 6))
            cv.set(dx + 1, dy - 1 if dy == 6 else dy, c("cream", 6))
            cv.set(dx, dy, c("cream", 5))
            cv.set(dx + 1, dy, c("kinari", 3))
    # Sunlit front aluminum tray lip (y=7)
    cv.hline(2, 11, 7, c("coolwhite", 5))
    cv.hline(2, 6, 7, c("white", 6))
    cv.set(12, 7, c("steel", 3))

    # 4. Four Stacked Baking Trays Holding Rolls & Pastries Inside Open Steel Frame (y=9..24)
    # Tray 2 (y=9..11): Proofing cream dough buns
    for bx in (3, 6, 9):
        cv.set(bx, 9, c("white", 6))
        cv.set(bx + 1, 9, c("cream", 6))
        cv.hline(bx, bx + 1, 10, c("cream", 5))
    cv.hline(2, 11, 11, c("steel", 5))          # aluminum bun pan 2
    cv.set(12, 10, c("steel", 4))               # 3/4 side slide rail

    # Tray 3 (y=13..15): Light-golden par-baked butter rolls
    for bx in (3, 6, 9):
        cv.set(bx, 13, c("cream", 6))
        cv.set(bx + 1, 13, c("yellow", 5))
        cv.hline(bx, bx + 1, 14, c("yellow", 4))
    cv.hline(2, 11, 15, c("steel", 5))          # aluminum bun pan 3
    cv.set(12, 14, c("steel", 4))

    # Tray 4 (y=17..19): Freshly baked golden croissants & melon-pan cooling
    for bx, top_c, bot_c in (
        (3, c("yellow", 5), c("orange", 4)),
        (6, c("cream", 6), c("yellow", 5)),
        (9, c("yellow", 5), c("cha", 5)),
    ):
        cv.set(bx, 17, top_c)
        cv.set(bx + 1, 17, bot_c)
        cv.hline(bx, bx + 1, 18, bot_c)
    cv.hline(2, 11, 19, c("steel", 5))          # aluminum bun pan 4
    cv.set(12, 18, c("steel", 4))

    # Tray 5 (y=21..23): Crusty golden-brown dinner rolls & mini loaves
    for bx in (3, 6, 9):
        cv.set(bx, 21, c("yellow", 5))
        cv.set(bx + 1, 21, c("orange", 4))
        cv.set(bx, 22, c("orange", 4))
        cv.set(bx + 1, 22, c("cha", 4))
    cv.hline(2, 11, 23, c("steel", 5))          # aluminum bun pan 5
    cv.set(12, 22, c("steel", 4))

    # Crisp foreground vertical stainless rack uprights (x=1..2 and x=11)
    cv.vline(1, 3, 26, c("steel", 0))
    cv.vline(2, 3, 26, c("white", 6))           # gleaming front-left steel upright
    for ty in (8, 12, 16, 20, 24):
        cv.set(2, ty, c("steel", 4))
    cv.vline(11, 3, 26, c("steel", 4))          # front-right steel upright

    # 5. Lower Steel Tie-Bar & 4 Tiny Swivel Caster Wheels (y=25..29)
    cv.hline(2, 12, 25, c("steel", 4))
    cv.hline(2, 12, 26, c("steel", 1))
    # Rear casters peeking in 3/4 depth (x=4..5 and x=12..13)
    cv.set(4, 27, c("steel", 3)); cv.set(4, 28, c("kuro", 1))
    cv.set(12, 26, c("steel", 4))
    cv.set(12, 27, c("kuro", 1)); cv.set(13, 27, c("kuro", 0))
    # Front-left caster (x=2..3, y=27..29) & front-right caster (x=10..11, y=27..29)
    for wx in (2, 10):
        cv.hline(wx, wx + 1, 27, c("coolwhite", 5))  # swivel fork bracket
        cv.set(wx, 28, c("kuro", 2))
        cv.set(wx + 1, 28, c("kuro", 0))
        cv.hline(wx, wx + 1, 29, c("kuro", 0))

    return cv.save("jp-ogv2-in-sh-proof-rack.png")


# =============================================================================
# 5. jp-ogv2-in-sh-returns-shelf.png (16x32)
# Bookstore backroom wooden return-stock shelving unit (henpin-dana)
# =============================================================================
def gen_returns_shelf() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_cabinet_16()

    # 2. Sunlit Warm Timber 3/4 Top Shelf + Right Side Wall (x=1..13, y=3..28)
    cv.hline(2, 11, 3, c("darkwood", 0))
    cv.set(12, 4, c("darkwood", 0))
    cv.vline(1, 4, 28, c("darkwood", 0))
    cv.vline(13, 5, 28, c("darkwood", 0))
    cv.vline(12, 5, 27, c("wood", 3))           # 3/4 right wooden side panel

    for y in range(4, 9):
        for x in range(2, 12):
            if y == 4:
                col = c("cedar", 6) if x < 8 else c("cedar", 5)
            elif y == 8:
                col = c("cedar", 6) if x < 9 else c("cedar", 5)  # sunlit front edge
            else:
                col = c("cedar", 5) if x < 8 else c("cedar", 4)
            cv.set(x, y, col)
    cv.hline(2, 12, 9, c("darkwood", 0))

    # --- Top Prop: String-Tied Bundle of Paperback Manga / Magazines (x=4..10, y=1..7) ---
    cv.hline(4, 10, 7, c("wood", 3))            # bundle contact shadow on top shelf
    # Colorful top magazine cover (x=4..9, y=1..3)
    cv.hline(5, 9, 1, c("navy", 1))
    cv.rect(4, 2, 9, 3, c("blue", 4))           # glossy blue manga magazine cover
    cv.set(5, 2, c("yellow", 5))                # bold yellow manga masthead
    cv.set(6, 2, c("red", 4))
    cv.set(8, 3, c("pink", 4))
    # Thick layered paper page edges (y=4..6)
    cv.hline(4, 9, 4, c("white", 6))
    cv.hline(4, 9, 5, c("cream", 5))
    cv.hline(4, 9, 6, c("cream", 3))
    cv.vline(10, 2, 6, c("cream", 2))           # 3/4 right page block edge
    # Crossed white hemp packing string & bow + pink return slip!
    cv.vline(7, 1, 6, c("white", 6))            # vertical twine band
    cv.hline(4, 9, 3, c("straw", 5))            # horizontal twine band
    cv.set(7, 1, c("white", 6))                 # string bow knot on top
    cv.set(6, 1, c("cream", 6))
    cv.set(5, 3, c("pink", 5))                  # pink return slip tucked under string!

    # 3. Two Recessed Backroom Shelves w/ Stacked Book Piles & Slip Tags (y=10..28)
    cv.vline(2, 10, 27, c("cedar", 5))          # left timber upright
    cv.vline(11, 10, 27, c("cedar", 4))         # right timber upright
    cv.rect(3, 10, 10, 26, c("darkwood", 1))
    cv.hline(3, 10, 10, c("darkwood", 0))

    # --- Shelf 1 (y=11..16): Neat Horizontal Manga Piles + Jutting Return Slip Tags ---
    # Left stack (x=3..6, y=11..16): Alternating spines & page blocks
    cv.hline(3, 6, 11, c("red", 4))             # top comic cover
    cv.hline(3, 6, 12, c("white", 6))           # page block
    cv.hline(3, 6, 13, c("teal", 4))            # spine
    cv.hline(3, 6, 14, c("cream", 6))           # page block
    cv.hline(3, 6, 15, c("orange", 4))          # spine
    cv.hline(3, 6, 16, c("cream", 5))
    cv.vline(5, 11, 16, c("straw", 5))          # vertical packing string

    # Right stack (x=7..10, y=12..16): Larger weekly magazines
    cv.hline(7, 10, 12, c("yellow", 5))
    cv.hline(7, 10, 13, c("white", 6))
    cv.hline(7, 10, 14, c("blue", 4))
    cv.hline(7, 10, 15, c("cream", 5))
    cv.hline(7, 10, 16, c("green", 4))

    # Middle Wooden Shelf Plank (y=17..18) + Hanging Return Slip Tags (denpyo)!
    cv.hline(2, 11, 17, c("cedar", 5))
    cv.hline(2, 11, 18, c("darkwood", 0))
    cv.set(4, 17, c("pink", 5)); cv.set(4, 18, c("pink", 4))     # hanging pink slip tag!
    cv.set(8, 17, c("yellow", 5)); cv.set(8, 18, c("cream", 6))  # hanging yellow slip tag!

    # --- Shelf 2 (y=19..25): Kraft Return Carton & Paperback Stack ---
    cv.hline(3, 10, 19, c("darkwood", 0))
    # Left: Kraft publisher-return cardboard box (x=3..6, y=20..25)
    cv.hline(3, 6, 20, c("cedar", 6))           # box top lid seam
    cv.rect(3, 21, 6, 25, c("cedar", 4))
    cv.vline(6, 21, 25, c("wood", 3))
    cv.rect(4, 22, 5, 23, c("white", 6))        # white return shipping label
    cv.set(5, 22, c("red", 4))                  # red "返品" stamp pip

    # Right: Stacked bunkobon paperbacks w/ slip tag (x=7..10, y=21..25)
    cv.hline(7, 10, 21, c("cream", 6))
    cv.hline(7, 10, 22, c("red", 3))
    cv.hline(7, 10, 23, c("white", 6))
    cv.hline(7, 10, 24, c("navy", 3))
    cv.hline(7, 10, 25, c("cream", 5))
    cv.set(9, 21, c("yellow", 5))               # protruding yellow bookmark/slip

    # 4. Sturdy Wooden Base Plinth & Feet (y=26..29)
    cv.hline(2, 11, 26, c("cedar", 5))
    cv.hline(2, 12, 27, c("wood", 3))
    cv.hline(1, 13, 28, c("darkwood", 0))
    cv.hline(2, 4, 29, c("darkwood", 0))
    cv.hline(10, 12, 29, c("darkwood", 0))

    return cv.save("jp-ogv2-in-sh-returns-shelf.png")


# =============================================================================
# 6. jp-ogv2-in-sh-stock-shelf.png (16x32)
# Japanese pharmacy / drugstore back-stock medicine shelving cabinet
# =============================================================================
def gen_pharmacy_stock_shelf() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_cabinet_16()

    # 2. Clean Enameled White/Cream 3/4 Top Roof Plane (x=1..13, y=2..8)
    cv.hline(2, 11, 2, c("coolwhite", 1))
    cv.set(12, 3, c("coolwhite", 1))
    cv.vline(1, 3, 28, c("steel", 0))
    cv.vline(13, 4, 28, c("steel", 0))
    cv.vline(12, 4, 27, c("coolwhite", 2))      # 3/4 right enameled steel side panel

    # Crisp clinical white/cream 3/4 top deck (x=2..11, y=3..6)
    cv.rect(2, 3, 11, 6, c("coolwhite", 5))
    cv.hline(2, 10, 3, c("white", 6))           # sunlit NW roof crest
    cv.vline(2, 3, 6, c("white", 6))            # sunlit left bevel
    cv.vline(11, 3, 6, c("coolwhite", 4))
    # Small white gauze/first-aid stock box resting on top left (x=4..7, y=1..5)
    cv.hline(4, 7, 1, c("coolwhite", 2))
    cv.hline(4, 7, 2, c("white", 6))
    cv.rect(4, 3, 7, 4, c("cream", 6))
    cv.set(5, 3, c("red", 4))                   # tiny red medical cross pip
    cv.hline(4, 7, 5, c("coolwhite", 3))

    # Sunlit front top brow & emerald pharmacy classification band (y=7..8)
    cv.hline(2, 11, 7, c("white", 6))
    cv.set(12, 7, c("coolwhite", 3))
    cv.hline(2, 11, 8, c("green", 4))           # iconic Japanese drugstore green header strip
    cv.set(3, 8, c("white", 6))                 # tiny white cross pip
    cv.set(4, 8, c("green", 5))
    cv.set(12, 8, c("green", 2))

    # 3. Three Neat Recessed Medicine Shelves (y=9..26)
    cv.vline(2, 9, 27, c("white", 6))           # left white steel upright
    cv.vline(11, 9, 27, c("coolwhite", 4))      # right white steel upright
    cv.rect(3, 9, 10, 26, c("tile", 1))         # clinical slate-shadowed cabinet interior

    # --- Shelf 1 (y=9..13): Colorful Boxed OTC Medicine Packs ---
    cv.hline(3, 10, 9, c("coolwhite", 3))
    # 4 distinct OTC medicine boxes (cold blue, fever red, vitamin yellow, stomach green)
    # Box 1 (x=3..4): Blue/white cold relief pack
    cv.hline(3, 4, 10, c("white", 6))
    cv.rect(3, 11, 4, 13, c("blue", 4))
    cv.set(3, 12, c("white", 6))
    # Box 2 (x=5..6): Red/white analgesic pack
    cv.hline(5, 6, 10, c("red", 4))
    cv.rect(5, 11, 6, 13, c("white", 6))
    cv.set(6, 12, c("red", 4))
    # Box 3 (x=7..8): Golden-amber vitamin/kampo box
    cv.hline(7, 8, 10, c("yellow", 5))
    cv.rect(7, 11, 8, 13, c("orange", 4))
    cv.set(7, 12, c("cream", 6))
    # Box 4 (x=9..10): Mint/emerald digestive pack
    cv.hline(9, 10, 10, c("white", 6))
    cv.rect(9, 11, 10, 13, c("green", 4))
    cv.set(9, 12, c("a0dca0" if False else "green", 5))

    # Shelf 1 white steel lip w/ colored index tags (y=14)
    cv.hline(2, 11, 14, c("white", 6))
    cv.set(4, 14, c("blue", 4))
    cv.set(8, 14, c("orange", 4))

    # --- Shelf 2 (y=15..19): Amber Glass Syrup Bottles & Antiseptic Vials ---
    cv.hline(3, 10, 15, c("tile", 0))
    # 3 amber cough-syrup / nutrient tonic bottles (x=3..4, 5..6, 7..8) + teal bottle (x=9..10)
    for bx in (3, 5, 7):
        cv.set(bx, 16, c("white", 6))           # white safety screw cap
        cv.set(bx + 1, 16, c("coolwhite", 4))
        cv.rect(bx, 17, bx + 1, 19, c("cha", 4))     # dark amber pharmacy glass!
        cv.set(bx, 17, c("orange", 4))          # amber glass shoulder glint
        cv.set(bx, 18, c("cream", 6))           # crisp white dosage label
    # Teal antiseptic / eye-wash bottle on right (x=9..10)
    cv.set(9, 16, c("white", 6))
    cv.rect(9, 17, 10, 19, c("teal", 4))
    cv.set(9, 18, c("white", 6))

    # Shelf 2 white steel lip (y=20)
    cv.hline(2, 11, 20, c("white", 6))
    cv.set(5, 20, c("red", 4))
    cv.set(9, 20, c("teal", 4))

    # --- Shelf 3 (y=21..26): Labeled White Plastic Pharmacy Organizer Trays ---
    cv.hline(3, 10, 21, c("tile", 0))
    # Blister-pack foil & gauze tops peeking out of trays (y=22)
    cv.hline(3, 6, 22, c("coolwhite", 5))
    cv.set(4, 22, c("pink", 4))
    cv.hline(7, 10, 22, c("cream", 6))
    cv.set(9, 22, c("teal", 5))
    # Left white pull-out bin (x=3..6, y=23..26)
    cv.rect(3, 23, 6, 26, c("white", 6))
    cv.vline(6, 23, 26, c("coolwhite", 4))
    cv.hline(4, 5, 24, c("teal", 4))            # cyan category label sticker
    cv.hline(4, 5, 25, c("coolwhite", 3))       # bin finger pull
    # Right white pull-out bin (x=7..10, y=23..26)
    cv.rect(7, 23, 10, 26, c("white", 6))
    cv.vline(10, 23, 26, c("coolwhite", 4))
    cv.hline(8, 9, 24, c("orange", 4))          # amber category label sticker
    cv.hline(8, 9, 25, c("coolwhite", 3))

    # 4. Enameled Steel Base Plinth & Feet (y=27..29)
    cv.hline(2, 11, 27, c("coolwhite", 4))
    cv.hline(1, 13, 28, c("steel", 1))
    cv.hline(2, 4, 29, c("steel", 0))
    cv.hline(10, 12, 29, c("steel", 0))

    return cv.save("jp-ogv2-in-sh-stock-shelf.png")


# =============================================================================
# 7. jp-ogv2-in-fd-fridge.png (16x32)
# Commercial stainless-steel upright restaurant kitchen refrigerator
# =============================================================================
def gen_commercial_fridge() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow (shifted slightly right for 11px front + 3/4 side)
    for x in range(2, 15):
        cv.shadow(x, 29, core=(3 <= x <= 13))
        cv.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 15):
        cv.shadow(x, 31, core=False)
    for y in range(26, 31):
        cv.shadow(15, y, core=False)

    # 2. Outer Brushed-Steel Silhouette & 3/4 Right Side Wall (x=1..14, y=1..29)
    cv.hline(2, 12, 1, c("steel", 1))
    cv.set(13, 2, c("steel", 1))
    cv.vline(1, 2, 28, c("kuro", 0))
    cv.vline(14, 3, 28, c("kuro", 0))
    cv.vline(13, 3, 27, c("steel", 2))          # 3/4 right stainless side wall
    cv.set(13, 9, c("kuro", 1))                 # top condenser seam on side

    # 3. Visible Brushed-Steel 3/4 Top Condenser Housing w/ Vents (y=2..9)
    # 3/4 horizontal top condenser slab (x=2..12, y=2..5)
    cv.rect(2, 2, 12, 5, c("steel", 4))
    cv.hline(2, 11, 2, c("white", 6))           # sunlit NW aluminum/steel crest
    cv.vline(2, 2, 5, c("coolwhite", 5))
    cv.vline(12, 2, 5, c("steel", 3))
    # Top compressor exhaust grille (x=4..10, y=3..4)
    cv.hline(4, 10, 3, c("kuro", 1))
    cv.hline(4, 10, 4, c("steel", 2))
    cv.set(6, 3, c("steel", 4))
    cv.set(8, 3, c("steel", 4))
    # Overhanging front condenser brow (y=6)
    cv.hline(2, 12, 6, c("white", 6))
    cv.hline(9, 12, 6, c("coolwhite", 5))
    cv.set(13, 6, c("steel", 3))

    # Front Condenser Fascia: Louvered Vents & Tiny Green Digital Temp Readout (y=7..9)
    cv.rect(2, 7, 12, 9, c("steel", 3))
    cv.vline(2, 7, 9, c("steel", 5))
    # Left horizontal cooling louvers (x=3..7, y=7..8)
    cv.hline(3, 7, 7, c("kuro", 1))
    cv.hline(3, 7, 8, c("kuro", 1))
    cv.set(3, 9, c("blue", 4))                  # tiny Hoshizaki-style blue badge pip
    # Glowing emerald-green digital thermometer bezel on right (x=9..11, y=7..8)
    cv.rect(9, 7, 11, 8, c("kuro", 0))
    cv.set(9, 7, c("green", 5))                 # glowing green -2°C LED readout!
    cv.set(10, 7, c("green", 4))
    cv.set(11, 8, c("teal", 5))
    cv.hline(2, 12, 9, c("kuro", 1))            # deep shadow under condenser head

    # 4. Vertical Double-Section Stainless Doors w/ Recessed Chrome Handle Bars (y=10..27)
    # Left Door (x=2..6, 5px wide) + Center Seam (x=7) + Right Door (x=8..12, 5px wide)
    for y in range(10, 28):
        # Left Door brushed steel gradient + subtle diagonal specular sheen
        for x in range(2, 7):
            if x == 2:
                col = c("white", 6) if y < 18 else c("coolwhite", 5)
            elif (x + y) in (15, 16, 25):
                col = c("coolwhite", 5)         # brushed stainless specular sheen
            elif x <= 4:
                col = c("steel", 5) if y < 22 else c("steel", 4)
            else:
                col = c("steel", 4)
            cv.set(x, y, col)

        # Center vertical magnetic door gasket seam (x=7)
        cv.set(7, y, c("kuro", 1))

        # Right Door brushed steel gradient
        for x in range(8, 13):
            if x == 12:
                col = c("steel", 3)
            elif (x + y) in (21, 22):
                col = c("steel", 5)
            elif x <= 10:
                col = c("steel", 4)
            else:
                col = c("steel", 3) if y > 18 else c("steel", 4)
            cv.set(x, y, col)

    # Top door bevel highlights & key locks (y=10..11)
    cv.hline(2, 6, 10, c("white", 6))
    cv.hline(8, 12, 10, c("coolwhite", 5))
    cv.set(6, 11, c("steel", 2))                # door lock cylinder left
    cv.set(8, 11, c("steel", 2))                # door lock cylinder right

    # Twin Recessed Vertical Chrome Handle Bars (y=14..21)
    # Left handle (x=5..6): gleam bar at x=5, dark finger recess at x=6
    cv.vline(5, 14, 21, c("white", 6))
    cv.vline(6, 14, 21, c("kuro", 0))
    cv.hline(5, 6, 14, c("steel", 2))
    cv.hline(5, 6, 21, c("steel", 5))
    # Right handle (x=8..9): dark finger recess at x=8, gleam bar at x=9
    cv.vline(8, 14, 21, c("kuro", 0))
    cv.vline(9, 14, 21, c("white", 6))
    cv.hline(8, 9, 14, c("steel", 2))
    cv.hline(8, 9, 21, c("steel", 5))

    # 5. Heavy Stainless Kickplate & Commercial Caster Legs (y=28..29)
    cv.hline(2, 13, 28, c("steel", 2))
    cv.hline(2, 4, 29, c("kuro", 0))
    cv.hline(11, 13, 29, c("kuro", 0))

    return cv.save("jp-ogv2-in-fd-fridge.png")


# =============================================================================
# 8. jp-ogv2-in-fd-ticket-machine.png (16x32)
# Iconic Japanese ramen/gyudon shop meal-ticket vending machine (shokkenki)
# =============================================================================
def gen_ticket_machine() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_cabinet_16()

    # 2. Outer Silhouette & 3/4 Right Side Return (x=1..13, y=1..29)
    cv.hline(2, 11, 1, c("cream", 1))
    cv.set(12, 2, c("cream", 1))
    cv.vline(1, 2, 28, c("cream", 0))
    cv.vline(1, 7, 9, c("red", 0))
    cv.vline(13, 3, 28, c("kuro", 0))
    cv.vline(12, 3, 27, c("cream", 2))          # 3/4 right painted steel side
    cv.vline(12, 7, 9, c("red", 2))

    # 3. Visible Cream & Crimson-Red 3/4 Top Slab (y=2..7, 6px deep!)
    cv.rect(2, 2, 11, 6, c("cream", 5))
    cv.hline(2, 10, 2, c("white", 6))           # sunlit NW cream crest
    cv.vline(2, 2, 6, c("white", 6))
    cv.vline(11, 2, 6, c("cream", 4))
    # Crimson-red accent panel inset on 3/4 roof front (x=3..10, y=5..6)
    cv.hline(3, 10, 5, c("red", 4))
    cv.hline(3, 10, 6, c("red", 5))
    # Top service lock & vent slot (x=5..8, y=3)
    cv.hline(5, 8, 3, c("cream", 3))
    # Sunlit crimson front roof brow (y=7)
    cv.hline(2, 11, 7, c("red", 5))
    cv.hline(8, 11, 7, c("red", 4))

    # 4. Crimson-Red "食券" (Meal Ticket) Marquee Header (y=8..9)
    cv.rect(2, 8, 11, 9, c("red", 3))
    # Crisp white & golden kanji-inspired "食券" strokes
    for kx, ky, col in (
        (4, 8, c("white", 6)), (5, 8, c("yellow", 5)),
        (4, 9, c("cream", 6)), (5, 9, c("white", 6)),
        (8, 8, c("white", 6)), (9, 8, c("white", 6)),
        (8, 9, c("yellow", 5)), (9, 9, c("cream", 6)),
    ):
        cv.set(kx, ky, col)

    # 5. Recessed Button Faceplate, Colorful Menu Push-Button Grid & Bill/Coin Slots (y=10..20)
    cv.vline(2, 10, 20, c("cream", 6))
    cv.vline(11, 10, 20, c("cream", 4))
    cv.rect(3, 10, 10, 20, c("kuro", 1))        # dark recessed console matrix
    cv.hline(3, 10, 10, c("coolwhite", 4))      # top console bezel light

    # Top Row (y=11..12): 2 Large Featured Photo Buttons (Special Ramen & Gyudon Set) + Yen LED
    # Big crimson button 1 (x=3..4, y=11..12)
    cv.rect(3, 11, 4, 12, c("red", 4))
    cv.set(3, 11, c("yellow", 5))
    # Big amber button 2 (x=5..6, y=11..12)
    cv.rect(5, 11, 6, 12, c("orange", 4))
    cv.set(5, 11, c("cream", 6))
    # Red 7-segment inserted-yen LED display on right (x=8..10, y=11..12)
    cv.rect(8, 11, 10, 12, c("kuro", 0))
    cv.set(8, 11, c("red", 4))
    cv.set(9, 11, c("orange", 5))
    cv.set(10, 11, c("red", 5))

    # Dense Glowing Grid of Colorful Menu-Item Push Buttons (x=3..7, y=14, 16, 18, 19)
    button_rows = [
        # y=14: Main noodle bowls (crimson & amber)
        (14, [c("red", 5), c("red", 4), c("orange", 5), c("orange", 4), c("yellow", 5)]),
        # y=16: Side rice bowls & gyoza (cream & amber/green)
        (16, [c("cream", 6), c("white", 6), c("yellow", 5), c("green", 5), c("green", 4)]),
        # y=18: Toppings — egg, chashu, nori (cream, pink, green, teal)
        (18, [c("pink", 5), c("cream", 6), c("cream", 5), c("green", 5), c("teal", 5)]),
        # y=19: Extra noodles / drinks
        (19, [c("yellow", 4), c("cream", 6), c("teal", 4), c("blue", 4), c("white", 6)]),
    ]
    for ry, cols in button_rows:
        for idx, bcol in enumerate(cols):
            cv.set(3 + idx, ry, bcol)

    # Right Payment Column: Bill Slot, Coin Slot & Return Lever (x=8..10, y=13..20)
    cv.vline(8, 13, 20, c("steel", 2))
    # Illuminated green paper-bill acceptor slot (x=9..10, y=14..15)
    cv.hline(9, 10, 14, c("green", 5))          # glowing green ¥1000 bill guide!
    cv.hline(9, 10, 15, c("kuro", 0))
    # Silver coin slot & chrome return lever (x=9..10, y=17..18)
    cv.set(9, 17, c("white", 6))                # gleaming coin slot
    cv.set(10, 17, c("steel", 4))
    cv.set(9, 18, c("orange", 5))               # return lever tip
    cv.set(10, 19, c("coolwhite", 4))

    # 6. Lower Cream Cabinet, Ticket Chute & Coin Return Cup (y=21..29)
    cv.hline(2, 11, 21, c("red", 4))            # classic crimson waist band
    cv.hline(2, 5, 21, c("red", 5))
    cv.set(12, 21, c("red", 2))

    cv.rect(2, 22, 11, 27, c("cream", 5))
    cv.vline(2, 22, 27, c("white", 6))
    cv.rect(8, 22, 11, 27, c("cream", 4))

    # Left: Recessed Meal-Ticket Chute w/ Printed Ticket Jutting Out (x=3..6, y=23..26)
    cv.rect(3, 23, 6, 26, c("kuro", 0))
    cv.hline(3, 6, 23, c("teal", 5))            # ticket-issued indicator light
    cv.set(4, 24, c("white", 6))                # crisp printed meal ticket!
    cv.set(5, 24, c("pink", 5))
    cv.set(4, 25, c("cream", 6))
    cv.hline(3, 6, 26, c("steel", 5))           # stainless ticket tray lip

    # Right: Recessed Coin Return Pocket (x=8..10, y=24..26)
    cv.set(10, 22, c("steel", 3))               # cabinet maintenance keyhole
    cv.rect(8, 24, 10, 26, c("kuro", 1))
    cv.hline(8, 10, 26, c("steel", 4))

    # Heavy Anti-Tip Steel Base Plate (y=28..29)
    cv.hline(1, 12, 28, c("kuro", 2))
    cv.hline(1, 13, 29, c("kuro", 0))

    return cv.save("jp-ogv2-in-fd-ticket-machine.png")


# =============================================================================
# 9. jp-ogv2-in-cv-atm.png (16x32)
# Japanese konbini convenience-store compact banking ATM kiosk
# =============================================================================
def gen_konbini_atm() -> Path:
    cv = Canvas(16, 32)
    c = cv.c

    # 1. Grounded cast shadow
    cv.shadow_cabinet_16()

    # 2. Rounded Cream-and-Emerald/Blue 3/4 Top Header Canopy (x=1..13, y=1..9)
    # Rounded top arch silhouette (tapered corners at y=1..2)
    cv.hline(3, 10, 1, c("teal", 1))
    cv.set(2, 2, c("coolwhite", 2))
    cv.set(11, 2, c("teal", 1))
    cv.set(12, 3, c("coolwhite", 2))
    cv.vline(1, 3, 28, c("steel", 0))
    cv.vline(13, 4, 28, c("steel", 0))
    cv.vline(12, 4, 27, c("coolwhite", 3))      # 3/4 right molded kiosk body cheek

    # Visible 3/4 Rounded Top Header Canopy Plane (x=2..11, y=2..6)
    cv.rect(2, 3, 11, 6, c("cream", 6))
    cv.hline(3, 10, 2, c("white", 6))           # sunlit rounded NW top crest
    cv.vline(2, 3, 6, c("white", 6))            # sunlit left molded cheek
    cv.vline(11, 3, 6, c("cream", 5))
    # Konbini Emerald-Green & Cobalt-Blue 3/4 Crown Inset on Canopy Top (x=4..9, y=3..5)
    cv.hline(4, 9, 3, c("green", 5))
    cv.hline(4, 9, 4, c("teal", 4))
    cv.hline(4, 9, 5, c("blue", 4))
    cv.vline(12, 6, 8, c("teal", 2))            # emerald wrap on 3/4 right cheek

    # Illuminated Emerald/Blue "ATM" Front Canopy Fascia (x=2..11, y=6..8)
    cv.hline(2, 11, 6, c("white", 6))           # crisp canopy brow highlight
    cv.hline(2, 11, 7, c("green", 4))
    cv.hline(2, 11, 8, c("blue", 4))
    # Bright white "ATM" pixel badge in center (x=4..9, y=7..8)
    cv.set(4, 7, c("white", 6)); cv.set(4, 8, c("white", 6))
    cv.set(6, 7, c("white", 6)); cv.set(6, 8, c("cream", 6))
    cv.set(8, 7, c("white", 6)); cv.set(9, 7, c("yellow", 5))
    cv.set(8, 8, c("white", 6))

    # 3. Recessed Glowing Cyan Touchscreen & Molded Privacy Wings (y=9..15)
    cv.vline(2, 9, 20, c("white", 6))           # left molded privacy wing highlight
    cv.vline(3, 9, 15, c("teal", 4))            # emerald inner privacy wing accent
    cv.vline(10, 9, 15, c("blue", 3))           # cobalt inner wing shadow
    cv.vline(11, 9, 20, c("cream", 5))          # right privacy wing front edge
    # Overhead convex rear-view security mirror above screen (x=4..9, y=9)
    cv.hline(4, 9, 9, c("steel", 3))
    cv.hline(5, 7, 9, c("glass", 6))

    # Angled recessed glowing cyan LCD touchscreen (x=4..9, y=10..14)
    cv.rect(4, 10, 9, 14, c("glass", 5))
    cv.hline(4, 9, 10, c("white", 6))           # bright screen UI title bar
    cv.set(4, 11, c("glass", 6))
    # Crisp Japanese ATM touch menu buttons (Withdrawal=green, Transfer=blue, Balance=amber)
    cv.rect(5, 11, 6, 12, c("green", 5))
    cv.rect(7, 11, 8, 12, c("blue", 4))
    cv.hline(5, 6, 13, c("yellow", 5))
    cv.hline(7, 8, 13, c("white", 6))
    cv.hline(4, 9, 14, c("glass", 3))

    # 4. Jutting 3/4 Horizontal Keypad Shelf, Card Reader & Cash Shutter (y=15..20)
    # Clearly visible horizontal/angled console shelf plane (x=2..11, y=15..19)
    cv.rect(3, 15, 10, 19, c("coolwhite", 4))
    # Receipt printer slot & glowing emerald IC card slot on upper console (y=15..16)
    cv.hline(4, 6, 15, c("kuro", 1))            # receipt slip slot
    cv.set(5, 15, c("white", 6))                # white receipt tip peeking
    cv.hline(8, 10, 15, c("green", 5))          # glowing green bank-card slot!
    cv.hline(8, 10, 16, c("teal", 3))

    # Left: Recessed Silver Numeric PIN Keypad (x=3..6, y=16..18)
    cv.rect(3, 16, 6, 18, c("steel", 3))
    cv.set(3, 16, c("white", 6)); cv.set(5, 16, c("white", 6))
    cv.set(4, 17, c("white", 6)); cv.set(6, 17, c("green", 4))   # green confirm key
    cv.set(3, 18, c("coolwhite", 5)); cv.set(6, 18, c("orange", 5))  # amber clear key

    # Right: Contactless NFC / IC reader pad (x=8..10, y=17..18)
    cv.rect(8, 17, 10, 18, c("glass", 6))
    cv.set(9, 17, c("blue", 4))

    # Wide Motorized Cash Bill Dispenser Shutter along front of console (x=4..9, y=19)
    cv.hline(4, 9, 19, c("kuro", 1))
    cv.hline(5, 8, 19, c("steel", 5))

    # Sunlit 3/4 Front Bullnose Lip of Console Shelf + Emerald/Blue Trim (y=20..21)
    cv.hline(2, 11, 20, c("white", 6))
    cv.set(11, 20, c("cream", 5))
    cv.set(12, 20, c("coolwhite", 4))
    cv.hline(2, 7, 21, c("green", 4))
    cv.hline(8, 11, 21, c("blue", 4))

    # 5. Clean Cream & Emerald Lower Kiosk Vault Pedestal (y=22..29)
    cv.rect(2, 22, 11, 27, c("cream", 6))
    cv.vline(2, 22, 27, c("white", 6))
    cv.vline(11, 22, 27, c("cream", 4))
    # Crisp vertical konbini emerald & blue livery stripe on left lower front (x=3)
    cv.vline(3, 22, 24, c("green", 4))
    cv.vline(3, 25, 27, c("blue", 4))
    # Subtle recessed vault door panel seam (x=5..10, y=23..26)
    cv.rect(5, 23, 10, 26, c("coolwhite", 5))
    cv.hline(5, 10, 23, c("coolwhite", 3))
    cv.set(9, 24, c("steel", 3))                # tiny security cylinder

    # Grounded dark slate kickplate plinth (y=28..29)
    cv.hline(2, 12, 28, c("steel", 1))
    cv.hline(1, 13, 29, c("steel", 0))

    return cv.save("jp-ogv2-in-cv-atm.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    builders = [
        gen_barber_chair_east,
        gen_bread_shelf,
        gen_bakery_oven,
        gen_proof_rack,
        gen_returns_shelf,
        gen_pharmacy_stock_shelf,
        gen_commercial_fridge,
        gen_ticket_machine,
        gen_konbini_atm,
    ]
    for fn in builders:
        p = fn()
        with Image.open(p) as im:
            print(f"wrote {p.name:36s} {im.size[0]:2d}x{im.size[1]:2d} {im.mode}")


if __name__ == "__main__":
    main()
