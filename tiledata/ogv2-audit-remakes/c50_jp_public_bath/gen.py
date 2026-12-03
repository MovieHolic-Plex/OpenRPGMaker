#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c50_jp_public_bath.

Generates all 10 jp_city Japanese sento public-bath, coin-laundry & public-facility
interior 3/4 top-down remake sprites:
  1. jp-ogv2-in-pb-changer.png          (16x32, 1x2) - Yen bill-to-coin changer machine
  2. jp-ogv2-in-pb-dryer.png            (16x32, 1x2) - Stacked 2-tier coin tumble dryer column
  3. jp-ogv2-in-pb-file-cabinet.png     (16x32, 1x2) - Koban/office 3-drawer metal filing cabinet
  4. jp-ogv2-in-pb-locker.png           (16x32, 1x2) - Sento wooden cubby locker (Shochiku-jo style)
  5. jp-ogv2-in-pb-lost-found-shelf.png (32x32, 2x2) - Koban/station lost-and-found storage rack
  6. jp-ogv2-in-pb-magazine-rack.png    (32x32, 2x2) - Bathhouse tiered magazine & manga display stand
  7. jp-ogv2-in-pb-milk-fridge.png      (16x32, 1x2) - Sento glass-front bottle-milk cooler fridge
  8. jp-ogv2-in-pb-steel-locker.png     (16x32, 1x2) - Pale-blue/grey steel staff locker
  9. jp-ogv2-in-pb-vending.png          (16x32, 1x2) - Laundromat detergent & softener vending machine
 10. jp-ogv2-in-pb-washer.png           (16x32, 1x2) - Commercial coin-laundry front-load drum washer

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
    """Bounds-checked RGBA pixel canvas restricted to locked fable-city colors."""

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
        """Paint opaque 2-tone ground contact shadow only on transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["kuro"][0] if core else R["pavement"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-pb-changer.png (16x32, 1x2)
# Coin-laundry / sento yen bill-to-coin changer machine (両替機)
# =============================================================================
def gen_changer() -> Path:
    c = Canvas(16, 32)
    stl, cw, wht, kur = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    tel, org, yel, grn, red, crm = R["teal"], R["orange"], R["yellow"], R["green"], R["red"], R["cream"]

    # --- Visible 3/4 Steel & Teal Top Roof Slab (x=1..13, y=2..7 -> 6px deep roof) ---
    c.hline(2, 12, 2, tel[1])
    c.vline(1, 3, 28, stl[1])
    c.vline(13, 3, 28, kur[0])

    for y in range(3, 7):
        c.set(2, y, tel[4] if y < 5 else tel[3])        # left teal side trim
        c.set(11, y, stl[4])
        c.set(12, y, tel[2])                            # 3/4 right teal roof trim
        for x in range(3, 11):
            if y == 3:
                col = cw[5] if x < 9 else stl[5]
            elif y == 5 and 5 <= x <= 8:
                col = stl[3] if x < 7 else stl[4]       # top service hatch seam
            else:
                col = stl[6] if (x + y < 11) else stl[5]
            c.set(x, y, col)

    # Small coin-rest dish / service key cylinder on top slab (x=8..10, y=4)
    c.set(9, 4, wht[6]); c.set(10, 4, stl[2])

    # Crisp sunlit front bullnose lip of top roof (y=7)
    c.set(2, 7, tel[5])
    c.hline(3, 9, 7, wht[6])
    c.hline(10, 11, 7, cw[5])
    c.set(12, 7, tel[2])

    # --- Bright Amber "両替 / 1000->100" Header Bar (y=8..10) ---
    c.hline(2, 11, 8, org[5]); c.set(12, 8, org[3])
    c.hline(2, 11, 9, yel[5]); c.set(12, 9, org[3])
    # Crisp Japanese changer header glyphs / "100" badge pips on amber bar
    c.set(3, 9, red[3]); c.set(4, 9, wht[6])
    c.set(6, 9, org[2]); c.set(8, 9, wht[6]); c.set(9, 9, wht[6]); c.set(10, 9, org[3])
    c.hline(2, 11, 10, org[3]); c.set(12, 10, tel[1])

    # --- Brushed-Steel & Cream Front Chassis + 3/4 Shaded Teal Right Cheek (y=11..28) ---
    for y in range(11, 28):
        c.set(2, y, wht[6] if y < 20 else cw[5])        # sunlit left frame stile
        c.set(11, y, stl[4] if y < 20 else stl[3])      # right front frame stile
        c.set(12, y, tel[2] if y < 20 else tel[1])      # 3/4 shaded teal right cheek
        for x in range(3, 11):
            c.set(x, y, cw[5] if (x < 8 and y < 21) else cw[4])

    # --- Green LED Display Window & Status Pips (x=3..10, y=12..14) ---
    c.rect(3, 12, 8, 14, grn[0])
    c.hline(3, 8, 14, stl[3])
    # Glowing 7-segment green LED digits ("100" / ready glow)
    c.set(4, 12, grn[5]); c.set(5, 12, grn[4]); c.set(6, 12, grn[5]); c.set(7, 12, grn[5])
    c.set(4, 13, grn[4]); c.set(6, 13, grn[5]); c.set(7, 13, grn[4])
    # Active green & standby red lamp pips on right (x=9..10)
    c.set(9, 12, stl[2]); c.set(10, 12, grn[5])
    c.set(9, 13, stl[2]); c.set(10, 13, red[4])

    # --- 1000-Yen Bill Intake Slot + 500-Yen Coin Slot (y=16..19) ---
    # Bill acceptor bezel (x=3..8, y=16..19)
    c.rect(3, 16, 8, 19, stl[2])
    c.hline(3, 8, 16, stl[5])                           # top bezel highlight
    c.set(4, 16, grn[5]); c.set(7, 16, grn[5])          # green bill-entry guide LEDs
    c.hline(4, 7, 17, kur[0])                           # dark horizontal bill intake throat!
    c.hline(4, 7, 18, crm[5])                           # pale bill feed tongue
    c.set(5, 18, yel[4]); c.set(6, 18, yel[4])          # entry arrow decal

    # 500-yen coin insertion bezel on right (x=9..10, y=16..19)
    c.rect(9, 16, 10, 19, stl[5])
    c.set(10, 17, kur[0]); c.set(10, 18, kur[0])        # vertical coin slot
    c.set(9, 19, org[4])                                # coin return lever

    # Mid-chassis stainless divider & key lock (y=20..21)
    c.hline(2, 11, 20, stl[3])
    c.hline(2, 11, 21, wht[6])
    c.set(10, 21, stl[2])                               # cabinet key lock

    # --- Brushed-Steel Coin Dispensing Cup at Bottom (x=3..10, y=22..26) ---
    c.rect(3, 22, 10, 26, kur[0])                       # deep recessed dark coin chute
    c.hline(3, 10, 22, stl[1])
    c.vline(3, 23, 25, stl[4])
    c.vline(10, 23, 25, stl[2])
    # Gleaming dispensed 100-yen coins glinting inside cup (y=24)
    c.set(5, 24, wht[6]); c.set(6, 24, yel[5]); c.set(7, 24, cw[5]); c.set(8, 24, stl[5])
    # Curved brushed-stainless lower scoop lip (y=25..26)
    c.hline(3, 9, 25, wht[6]); c.set(10, 25, stl[5])
    c.hline(3, 10, 26, stl[4]); c.set(3, 26, stl[5]); c.set(10, 26, stl[2])

    # --- Recessed Steel Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kur[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-changer.png")


# =============================================================================
# 2. jp-ogv2-in-pb-dryer.png (16x32, 1x2)
# Stacked 2-tier Japanese coin-laundry tumble dryer column w/ exhaust vent collar
# =============================================================================
def gen_dryer() -> Path:
    c = Canvas(16, 32)
    wht, cw, stl, kur = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    gls, org, yel, pnk, blu, nav, red, crm = (
        R["glass"], R["orange"], R["yellow"], R["pink"], R["blue"], R["navy"], R["red"], R["cream"]
    )

    # --- Visible 3/4 White/Steel Top Plane + Exhaust Vent Collar (x=1..13, y=1..7) ---
    c.hline(2, 12, 2, stl[1])
    c.vline(1, 3, 28, stl[1])
    c.vline(13, 3, 28, kur[0])

    for y in range(3, 7):
        c.set(2, y, wht[6])
        c.set(11, y, cw[4])
        c.set(12, y, stl[4])                            # 3/4 right steel roof edge
        for x in range(3, 11):
            col = cw[5] if (x + y < 11) else stl[5]
            c.set(x, y, col)

    # Cylindrical galvanized exhaust vent collar on 3/4 top (x=5..10, y=1..5)
    c.hline(6, 9, 1, stl[1])
    c.set(5, 2, stl[2]); c.set(6, 2, wht[6]); c.set(7, 2, kur[1]); c.set(8, 2, kur[2]); c.set(9, 2, stl[5]); c.set(10, 2, stl[1])
    c.set(5, 3, stl[2]); c.set(6, 3, stl[6]); c.set(7, 3, stl[5]); c.set(8, 3, stl[4]); c.set(9, 3, stl[3]); c.set(10, 3, stl[1])
    c.hline(6, 9, 4, stl[4]); c.set(6, 4, wht[6])
    c.hline(6, 10, 5, cw[2])                            # collar contact shadow on top deck

    # Crisp sunlit front roof bullnose lip (y=7)
    c.hline(2, 9, 7, wht[6])
    c.hline(10, 11, 7, cw[5])
    c.set(12, 7, stl[3])

    # --- Full Column Enamel Body + 3/4 Shaded Right Cheek (y=8..28) ---
    for y in range(8, 28):
        c.set(2, y, wht[6] if y < 18 else cw[5])
        c.set(11, y, cw[4] if y < 18 else cw[3])
        c.set(12, y, cw[2] if y < 18 else stl[3])       # 3/4 shaded right cheek
        for x in range(3, 11):
            c.set(x, y, wht[5] if x < 8 else cw[5])

    # Helper to paint an 8x8 circular dark-glass tumbler door w/ chrome rim (cx=6.5)
    def paint_dryer_door(cy: float, cloth_hi: tuple[int, int, int, int], cloth_mid: tuple[int, int, int, int]) -> None:
        y_start = int(cy - 3.5)
        for dy in range(y_start, y_start + 8):
            for dx in range(3, 11):
                dist2 = (dx - 6.5) ** 2 + (dy - cy) ** 2
                if dist2 > 14.5:
                    continue
                elif dist2 >= 7.2:
                    # Chrome outer bezel ring
                    if dist2 >= 11.8:
                        c.set(dx, dy, stl[2] if dy < cy else stl[1])
                    else:
                        c.set(dx, dy, wht[6] if (dx + dy < cy + 6.5) else stl[4])
                else:
                    # Dark tinted drum glass + warm tumbling clothes + glass glint
                    if dx == 5 and dy == y_start + 2:
                        c.set(dx, dy, wht[6])
                    elif dx == 6 and dy == y_start + 2:
                        c.set(dx, dy, gls[5])
                    elif dy <= cy:
                        c.set(dx, dy, gls[0] if (dx + dy) % 2 == 0 else kur[1])
                    elif dy == int(cy + 0.5) + 1:
                        c.set(dx, dy, cloth_hi if dx in (5, 6, 7) else cloth_mid)
                    else:
                        c.set(dx, dy, cloth_mid if dx < 7 else kur[2])
        # Chrome door pull tab on right rim
        ry = int(cy)
        c.set(10, ry, wht[6]); c.set(10, ry + 1, stl[2])

    # Upper Tier Circular Tumbler Door (y=9..16, cy=12.5) - warm coral/cream towels
    c.hline(2, 11, 8, stl[4]); c.set(3, 8, org[4])      # upper unit header & amber #1 badge
    paint_dryer_door(12.5, crm[6], org[4])

    # --- Central Coin-Box & Digital Timer Divider Band (y=17..19) ---
    c.hline(2, 11, 17, stl[2])
    c.rect(2, 18, 11, 19, nav[1])
    c.set(12, 18, nav[0]); c.set(12, 19, nav[0])
    # Dual digital timer LEDs (left) + heat selector pips (mid) + silver coin box (right)
    c.set(3, 18, red[4]); c.set(4, 18, org[5])          # glowing LED countdown
    c.set(3, 19, nav[4]); c.set(4, 19, yel[5])
    c.set(6, 18, gls[6]); c.set(7, 18, org[4])          # high/med temp buttons
    c.rect(8, 18, 10, 19, stl[5])                       # central stainless coin box
    c.set(8, 18, wht[6])
    c.set(10, 18, kur[0])                               # vertical coin slot
    c.set(9, 19, yel[4])                                # coin return pip

    # Lower Tier Circular Tumbler Door (y=20..27, cy=23.5) - sky-blue & pink laundry
    paint_dryer_door(23.5, pnk[5], blu[4])

    # --- Lower Lint/Kick Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[2])
    c.hline(4, 9, 28, kur[1])                           # lower lint/air intake grille
    c.hline(1, 13, 29, kur[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-dryer.png")


# =============================================================================
# 3. jp-ogv2-in-pb-file-cabinet.png (16x32, 1x2)
# Police koban / public-office 3-drawer metal filing cabinet w/ folder & stamp tray
# =============================================================================
def gen_file_cabinet() -> Path:
    c = Canvas(16, 32)
    kaw, stl, cw, wht, kur = R["kawara"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    nav, blu, red, crm, wood = R["navy"], R["blue"], R["red"], R["cream"], R["wood"]

    # --- Visible 3/4 Cool-Grey Top Surface (x=1..13, y=3..8 -> 6px deep top) ---
    c.hline(2, 12, 3, kaw[1])
    c.vline(1, 4, 28, kaw[1])
    c.vline(13, 4, 28, kur[0])

    for y in range(4, 8):
        c.set(2, y, cw[5])
        c.set(12, y, kaw[4])
        for x in range(3, 12):
            if y == 4:
                col = cw[5] if x < 9 else kaw[6]
            else:
                col = kaw[6] if (x + y < 12) else kaw[5]
            c.set(x, y, col)

    # Crisp sunlit front bullnose lip (y=8) & top lock rail w/ silver cylinder lock (y=9)
    c.hline(2, 9, 8, cw[5]); c.hline(10, 12, 8, kaw[6])
    c.hline(2, 12, 9, kaw[2])
    c.set(2, 9, kaw[4])
    c.set(10, 9, stl[1]); c.set(11, 9, wht[6])          # plunger lock cylinder

    # --- Top Props: Koban Blue Dossier Folder (left) + Vermilion Hanko Stamp Tray (right) ---
    # 1) Koban binder/folder (x=3..7, y=2..6)
    c.hline(4, 8, 6, kaw[3])                            # folder contact shadow
    c.hline(3, 6, 2, nav[1])
    c.rect(3, 3, 6, 4, blu[4]); c.hline(3, 6, 3, blu[5])
    c.set(4, 4, wht[6])                                 # white spine/cover label
    c.hline(3, 7, 5, wht[6]); c.set(7, 4, cw[4])        # crisp white report sheets

    # 2) Japanese hanko / shachihata stamp & vermilion ink pad tray (x=8..11, y=4..6)
    c.hline(8, 11, 6, kaw[3])
    c.rect(8, 4, 11, 5, wood[4])                        # dark wooden stamp tray
    c.set(9, 4, red[4]); c.set(10, 4, red[5])           # bright vermilion shu-niku pad!
    c.set(8, 3, wood[6]); c.set(8, 4, crm[6])           # upright wooden hanko stamp

    # --- Cabinet Side Stiles + 3/4 Shaded Right Cheek (y=10..27) ---
    for y in range(10, 28):
        c.set(2, y, kaw[6] if y < 19 else kaw[5])
        c.set(11, y, kaw[4] if y < 19 else kaw[3])
        c.set(12, y, kaw[2] if y < 19 else kaw[1])      # 3/4 shaded right cabinet side

    # --- 3 Shaded Cool-Grey Drawers w/ Label Frames & Silver Pulls (y=10..27) ---
    for idx, y0 in enumerate((10, 16, 22)):
        c.hline(3, 10, y0, kur[1])                      # recessed top drawer seam
        c.hline(3, 8, y0 + 1, cw[4])                    # sunlit upper drawer bevel
        c.hline(9, 10, y0 + 1, kaw[5])

        for dy in range(2, 6):
            py = y0 + dy
            for x in range(3, 11):
                if dy == 5:
                    col = kaw[3]
                elif x <= 6:
                    col = kaw[5] if dy < 4 else kaw[4]
                else:
                    col = kaw[4] if dy < 4 else kaw[3]
                c.set(x, py, col)

        # Label frame w/ white/cream index card (y0 + 2)
        c.set(5, y0 + 2, stl[2])
        c.set(6, y0 + 2, wht[6] if idx < 2 else crm[6])
        c.set(7, y0 + 2, wht[6] if idx < 2 else crm[5])
        c.set(8, y0 + 2, stl[2])

        # Silver pull handle + dark finger recess (y0 + 4..5)
        c.set(5, y0 + 4, stl[5])
        c.set(6, y0 + 4, wht[6])
        c.set(7, y0 + 4, cw[5])
        c.set(8, y0 + 4, stl[4])
        c.hline(6, 7, y0 + 5, kur[1])

    # --- Recessed Steel Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, kaw[1])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kur[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-file-cabinet.png")


# =============================================================================
# 4. jp-ogv2-in-pb-locker.png (16x32, 1x2)
# Classic Japanese sento wooden shoe/changing cubby locker (松竹錠 Shochiku-jo style)
# =============================================================================
def gen_locker() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    crm, wht, yel, org, red, blu = R["cream"], R["white"], R["yellow"], R["orange"], R["red"], R["blue"]

    # --- Warm Cedar 3/4 Top Ledge (x=1..13, y=2..7 -> 6px deep cedar ledge) ---
    c.hline(2, 12, 2, dw[1])
    c.vline(1, 3, 28, dw[0])
    c.vline(13, 3, 28, dw[0])

    for y in range(3, 7):
        c.set(2, y, ced[6])                             # sunlit left cedar trim
        c.set(12, y, wood[4])                           # 3/4 right cedar trim
        for x in range(3, 12):
            if y == 3:
                col = ced[6] if x < 9 else ced[5]
            elif y == 5 and (x % 3 == 0):
                col = fw[4]                             # subtle warm hinoki grain line
            else:
                col = ced[5] if (x + y < 12) else wood[6]
            c.set(x, y, col)

    # Small folded white & indigo sento tenugui towel resting on top-left (x=3..6, y=2..4)
    c.hline(3, 6, 2, wht[6])
    c.set(3, 3, wht[6]); c.set(4, 3, blu[4]); c.set(5, 3, wht[6]); c.set(6, 3, crm[5])
    c.hline(3, 6, 4, crm[4])
    c.hline(4, 7, 5, wood[4])                           # towel contact shadow on cedar top

    # Crisp sunlit front cedar bullnose lip (y=7) & cornice shadow (y=8)
    c.hline(2, 9, 7, ced[6]); c.hline(10, 11, 7, ced[5]); c.set(12, 7, wood[4])
    c.hline(2, 12, 8, dw[2]); c.set(2, 8, wood[5])

    # --- Outer Cedar Frame + Center Divider + 3/4 Right Cheek (y=9..27) ---
    for y in range(9, 28):
        c.set(2, y, ced[5] if y < 19 else wood[5])      # sunlit left stile
        c.set(7, y, dw[2])                              # crisp center vertical cubby divider
        c.set(11, y, wood[4] if y < 19 else wood[3])    # right front stile
        c.set(12, y, wood[3] if y < 19 else wood[2])    # 3/4 shaded right wooden side

    # --- 2x3 Wooden Cubby Doors w/ Shochiku-jo Wooden Key Tags & Brass Plates ---
    # Left cubbies: x=3..6, Right cubbies: x=8..10 (4px & 3px wide inside frame, or let's make
    # x=2 left frame, x=3..6 left door (4px), x=7 divider, x=8..11 right door (4px), x=12 3/4 side!)
    for row_idx, y0 in enumerate((9, 15, 21)):
        c.hline(3, 6, y0, dw[1])                        # top recessed door seam (left)
        c.hline(8, 11, y0, dw[1])                       # top recessed door seam (right)

        for col_idx, (x0, x1) in enumerate(((3, 6), (8, 11))):
            is_left = (col_idx == 0)
            # Sunlit top bevel of wooden cubby door (y0 + 1)
            c.hline(x0, x1, y0 + 1, ced[6] if is_left else ced[5])
            # Warm cedar/honey door body (y0 + 2..4)
            for dy in (2, 3, 4):
                for x in range(x0, x1 + 1):
                    col = (ced[5] if x < x1 else wood[6]) if is_left else (ced[4] if x < x1 else wood[5])
                    c.set(x, y0 + dy, col)
            # Bottom bevel of cubby door (y0 + 5)
            c.hline(x0, x1, y0 + 5, wood[4] if is_left else wood[3])

            # Tiny brass number plate near top-left of door (x0, y0 + 2)
            c.set(x0, y0 + 2, yel[5] if is_left else org[4])
            c.set(x0 + 1, y0 + 2, org[4] if is_left else wood[5])

            # Iconic Shochiku-jo (松竹錠) vertical wooden paddle key tag on latch side (x1, y0+2..4)
            # One cubby (row 1, right) is currently in-use (wooden tag pulled out -> dark metal lock slot)
            if row_idx == 1 and not is_left:
                c.set(x1, y0 + 2, dw[1])
                c.set(x1, y0 + 3, yel[4])               # brass lock faceplate
                c.set(x1, y0 + 4, dw[1])
            else:
                c.set(x1, y0 + 2, crm[6])               # pale hinoki wood key paddle top
                c.set(x1, y0 + 3, red[4] if (row_idx + col_idx) % 2 == 0 else ced[6])  # painted number stripe
                c.set(x1, y0 + 4, dw[2])                # lock slot base

    # --- Recessed Cedar Base Plinth & Grounded Floor Shadow (y=27..31) ---
    c.hline(2, 11, 27, wood[4]); c.set(12, 27, wood[2])
    c.hline(2, 12, 28, dw[1])
    c.set(2, 28, wood[4]); c.set(11, 28, wood[3])
    c.hline(1, 13, 29, dw[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-locker.png")


# =============================================================================
# 5. jp-ogv2-in-pb-lost-found-shelf.png (32x32, 2x2)
# Koban / station lost-and-found wooden-and-steel storage rack (遺失物保管棚)
# =============================================================================
def gen_lost_found_shelf() -> Path:
    c = Canvas(32, 32)
    stl, kaw, cw, wht, kur = R["steel"], R["kawara"], R["coolwhite"], R["white"], R["kuro"]
    dw, wood, ced, cha = R["darkwood"], R["wood"], R["cedar"], R["cha"]
    blu, nav, gls, tel, red, yel, org, crm = (
        R["blue"], R["navy"], R["glass"], R["teal"], R["red"], R["yellow"], R["orange"], R["cream"]
    )

    # --- Visible 3/4 Wooden-and-Steel Top Shelf Deck (x=1..29, y=2..8 -> 7px top depth!) ---
    c.hline(2, 28, 2, kaw[1])
    c.vline(1, 3, 28, kaw[1])
    c.vline(29, 3, 28, kur[0])

    for y in range(3, 7):
        # Steel angle-iron corner posts on top corners
        c.set(2, y, cw[5]); c.set(3, y, kaw[5])
        c.set(27, y, kaw[4]); c.set(28, y, kaw[3])
        # Warm cedar/oak wooden top shelf board (x=4..26)
        for x in range(4, 27):
            if y == 3:
                col = ced[6] if x < 20 else ced[5]
            elif y == 5 and (x % 5 == 0):
                col = wood[5]
            else:
                col = ced[5] if x < 19 else wood[6]
            c.set(x, y, col)

    # Front cedar bullnose & steel top cross-rail (y=7..8)
    c.set(2, 7, wht[6]); c.set(3, 7, kaw[6])
    c.hline(4, 20, 7, ced[6]); c.hline(21, 26, 7, ced[5])
    c.set(27, 7, kaw[4]); c.set(28, 7, kaw[3])

    c.hline(2, 26, 8, stl[4]); c.hline(27, 28, 8, kaw[2])
    # Small green/white "遺失物 (Lost & Found)" label plate centered on top steel beam (x=13..17, y=8)
    c.set(13, 8, tel[3]); c.hline(14, 16, 8, wht[6]); c.set(17, 8, tel[3])

    # Top-Shelf Props (leaving clear visible wood top surface around them):
    # 1) Tagged translucent-blue lost-item bin on top-left (x=5..10, y=1..5)
    c.hline(5, 10, 1, blu[5])
    c.rect(5, 2, 10, 4, gls[4]); c.hline(5, 9, 2, gls[6])
    c.set(7, 3, wht[6]); c.set(8, 3, red[4])            # claim date sticker
    c.hline(5, 10, 5, wood[4])                          # bin contact shadow on top board
    # 2) Lost red baseball cap w/ white tag on top-right (x=20..24, y=2..5)
    c.hline(21, 23, 2, red[5])
    c.set(20, 3, red[5]); c.hline(21, 23, 3, red[4]); c.set(24, 3, red[3])
    c.hline(19, 21, 4, red[3]); c.set(22, 4, wht[6])    # cap visor + white paper tag
    c.hline(20, 24, 5, wood[4])

    # --- Steel Rack Uprights + 3/4 Shaded Right Side Depth w/ X-Brace (y=9..28) ---
    for y in range(9, 28):
        # Left front steel post (x=2..3)
        c.set(2, y, kaw[6] if y < 19 else kaw[5])
        c.set(3, y, stl[3])
        # Right front steel post (x=26) + 3/4 shaded right side panel (x=27..28)
        c.set(26, y, kaw[5] if y < 19 else kaw[4])
        c.set(27, y, kaw[2] if (y % 4 != 0) else kaw[4])  # side X-brace glint
        c.set(28, y, kaw[3] if (y % 4 == 2) else kaw[2])

    # =========================================================================
    # RECESSED SHELF 1 (y=9..17, wooden/steel shelf lip at y=18)
    # =========================================================================
    c.rect(4, 9, 25, 17, kur[1])                        # deep recessed shadow cavity
    c.hline(4, 25, 9, kur[0])                           # top beam overhang shadow
    c.vline(14, 9, 17, kaw[1])                          # subtle rear vertical divider bar

    # Item A: Neatly bundled Folded Umbrellas w/ J-handles & white tags (x=4..10, y=10..17)
    # Navy umbrella (x=5..6), Crimson umbrella (x=7..8), Clear/sky vinyl umbrella (x=9..10)
    c.set(5, 10, ced[6]); c.set(6, 10, ced[5]); c.set(5, 11, ced[5])   # wooden J-handle
    c.vline(5, 12, 17, nav[4]); c.vline(6, 12, 17, nav[2])
    c.set(5, 14, wht[6])                                               # hanging paper tag!

    c.set(7, 11, crm[6]); c.set(8, 11, crm[5])                         # curved white handle
    c.vline(7, 12, 17, red[4]); c.vline(8, 12, 17, red[2])
    c.set(7, 15, yel[5])                                               # yellow clasp band

    c.set(9, 10, wht[6]); c.set(10, 10, cw[4])
    c.vline(9, 11, 17, gls[5]); c.vline(10, 11, 17, gls[3])
    c.set(10, 14, wht[6])                                              # white claim tag

    # Item B: Lost Chestnut-Leather Commuter Satchel / Bag (x=12..18, y=11..17)
    c.hline(14, 16, 11, cha[4])                                        # top carry handle
    c.rect(12, 12, 18, 17, cha[4])
    c.hline(12, 17, 12, cha[6])                                        # sunlit leather flap top
    c.hline(12, 18, 14, cha[2])                                        # flap lower edge
    c.set(14, 14, yel[5]); c.set(16, 14, yel[5])                       # twin brass buckles!
    c.rect(13, 15, 17, 16, cha[5])
    c.set(18, 13, wht[6]); c.set(18, 14, red[4])                       # luggage claim tag

    # Item C: Lost Dark Wallet + Kraft Parcel Box w/ Red Sticker (x=20..25, y=12..17)
    c.rect(20, 12, 25, 17, crm[3])                                     # kraft box
    c.hline(20, 24, 12, crm[5])
    c.vline(25, 12, 17, crm[2])
    c.set(22, 13, red[4]); c.set(23, 13, wht[6])                       # koban seal sticker
    # Bifold leather wallet leaning in front (x=19..22, y=15..17)
    c.rect(19, 15, 22, 17, dw[3])
    c.hline(19, 21, 15, wood[5]); c.set(21, 16, yel[5])                # wallet clasp

    # Mid Shelf Wooden Surface Edge + Steel Crossbeam (y=18..19)
    c.hline(4, 20, 18, ced[6]); c.hline(21, 25, 18, ced[5])
    c.hline(3, 26, 19, stl[4]); c.set(27, 19, kaw[3])

    # =========================================================================
    # RECESSED SHELF 2 (y=20..26, lower shelf lip at y=27)
    # =========================================================================
    c.rect(4, 20, 25, 26, kur[1])
    c.hline(4, 25, 20, kur[0])

    # Bin 1 (Left, x=5..13, y=21..26): Sky-Blue Tagged Plastic Storage Bin w/ peeking scarf
    c.set(7, 21, yel[5]); c.set(8, 21, org[4]); c.set(10, 21, wht[6])  # lost items peeking
    c.hline(5, 13, 22, gls[6])                                         # 3/4 bin top rim
    c.rect(5, 23, 13, 26, blu[4])
    c.vline(5, 23, 26, blu[5]); c.vline(13, 23, 26, blu[2])
    c.rect(8, 24, 10, 25, wht[6]); c.set(8, 24, red[4])                # crisp ID label card

    # Bin 2 (Right, x=16..24, y=21..26): Cream/Teal Tagged Plastic Bin w/ thermos & gloves
    c.set(18, 21, stl[6]); c.set(19, 21, red[4]); c.set(22, 21, tel[5])
    c.hline(16, 24, 22, wht[6])                                        # 3/4 bin top rim
    c.rect(16, 23, 24, 26, tel[3])
    c.vline(16, 23, 26, tel[4]); c.vline(24, 23, 26, tel[1])
    c.rect(19, 24, 21, 25, crm[6]); c.set(19, 24, blu[4])              # crisp ID label card

    # Bottom Wooden/Steel Shelf Rail & Rack Legs (y=27..29)
    c.hline(4, 20, 27, ced[5]); c.hline(21, 25, 27, wood[5])
    c.hline(2, 28, 28, kaw[2])
    # Steel rack feet at corners, open dark floor shadow gap beneath middle (y=29)
    c.set(2, 29, kur[0]); c.set(3, 29, stl[3])
    c.set(26, 29, stl[2]); c.set(27, 29, kur[0]); c.set(28, 29, kur[0])
    for x in range(4, 26):
        c.shadow(x, 29, core=True)

    # --- Grounded Floor Shadow (y=30..31 + right cast x=29..31) ---
    for x in range(2, 30):
        c.shadow(x, 30, core=(3 <= x <= 28))
    for x in range(3, 29):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(29, y, core=(y >= 25))
        c.shadow(30, y, core=(y >= 26))
        if y >= 27:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-pb-lost-found-shelf.png")


# =============================================================================
# 6. jp-ogv2-in-pb-magazine-rack.png (32x32, 2x2)
# Bathhouse/waiting-room tiered magazine & weekly manga display stand
# =============================================================================
def gen_magazine_rack() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced, fw = R["darkwood"], R["wood"], R["cedar"], R["floorwood"]
    stl, cw, wht, kur = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    red, org, yel, grn, blu, pnk, tel, nav, crm = (
        R["red"], R["orange"], R["yellow"], R["green"], R["blue"],
        R["pink"], R["teal"], R["navy"], R["cream"],
    )

    # --- Visible 3/4 Warm-Cedar Top Shelf Cap (x=2..28, y=2..7 -> 6px top depth!) ---
    c.hline(3, 27, 2, dw[1])
    for y in range(3, 7):
        c.set(2, y, dw[0]); c.set(28, y, dw[0])
        c.set(3, y, ced[6]); c.set(27, y, wood[4])
        for x in range(4, 27):
            col = ced[6] if (y == 3 and x < 18) else (ced[5] if x < 19 else wood[6])
            c.set(x, y, col)
    # Front bullnose lip of top cap (y=7)
    c.set(2, 7, dw[0]); c.hline(3, 19, 7, ced[6]); c.hline(20, 27, 7, ced[5]); c.set(28, 7, dw[0])

    # Top-Cap Props: Stack of Weekly Manga Tankobon on left (x=5..11, y=1..5) + Sento Sign Card on right
    c.hline(6, 11, 1, blu[4])
    c.rect(5, 2, 11, 3, wht[6]); c.hline(5, 10, 2, yel[5]); c.set(6, 2, red[4])
    c.hline(5, 11, 4, org[4]); c.set(11, 3, crm[4])
    c.hline(5, 12, 5, wood[4])                          # manga stack shadow on top board
    # Small green waiting-room sign / mini cedar card stand (x=21..24, y=2..5)
    c.hline(21, 24, 2, tel[4]); c.hline(21, 24, 3, wht[6]); c.set(22, 3, red[4])
    c.hline(21, 24, 4, wood[5]); c.hline(21, 25, 5, wood[4])

    # --- Stepped Warm-Wood Side Cheeks & 3/4 Right Side Profile (y=8..28) ---
    # Each tier steps 1px forward at y=8..13, y=14..19, y=20..25 so the 3/4 stepped angle is unmistakable!
    for y in range(8, 28):
        lx = 2 if y < 14 else 1
        c.set(lx, y, dw[0])
        c.set(lx + 1, y, ced[6] if y < 20 else ced[5])
        c.set(27, y, wood[5] if y < 18 else wood[4])    # front edge of right wooden cheek
        c.set(28, y, wood[3])                           # 3/4 shaded right wooden side plane
        c.set(29, y, dw[0])

    # Helper to draw a colorful 4x5 glossy magazine or weekly manga cover
    def paint_cover(
        x0: int,
        y0: int,
        bg_hi: tuple[int, int, int, int],
        bg_dk: tuple[int, int, int, int],
        mast: tuple[int, int, int, int],
        art: tuple[int, int, int, int],
    ) -> None:
        # 4px wide (x0..x0+3), 5px tall (y0..y0+4)
        c.hline(x0, x0 + 3, y0, mast)                   # bold glossy masthead title bar
        c.set(x0, y0, wht[6])                           # glossy top-left corner glint
        for dy in range(1, 5):
            for dx in range(4):
                c.set(x0 + dx, y0 + dy, bg_hi if dx < 2 else bg_dk)
        # Cover illustration / manga character motif in center
        c.set(x0 + 1, y0 + 2, art); c.set(x0 + 2, y0 + 2, wht[6])
        c.set(x0 + 1, y0 + 3, crm[6]); c.set(x0 + 2, y0 + 3, art)

    # =========================================================================
    # TIER 1 (Upper Angled Rack: y=8..13)
    # =========================================================================
    c.rect(4, 8, 26, 12, dw[1])                         # recessed dark rack backing
    tier1_mags = [
        (4,  red[5], red[3], yel[5], wht[6]),           # Shonen Red Weekly
        (9,  blu[5], blu[3], wht[6], yel[5]),           # Sports/Travel Blue
        (14, yel[5], org[4], red[4], nav[3]),           # Weekly Manga Gold
        (19, pnk[5], pnk[3], wht[6], red[4]),           # Fashion/Shojo Rose
        (23, tel[5], tel[3], yel[5], crm[6]),           # Gourmet/Bathhouse Guide (narrow 4px at 23..26)
    ]
    for mx, bhi, bdk, mst, art in tier1_mags:
        paint_cover(mx, 8, bhi, bdk, mst, art)
    # Brushed-steel front keeper bar (y=12) + warm cedar tier lip (y=13)
    c.hline(4, 26, 12, stl[6]); c.hline(20, 26, 12, stl[4])
    c.hline(3, 26, 13, ced[5])

    # =========================================================================
    # TIER 2 (Middle Stepped Rack: y=14..19, stepped forward!)
    # =========================================================================
    c.rect(3, 14, 26, 18, dw[1])
    tier2_mags = [
        (3,  grn[5], grn[3], wht[6], yel[5]),           # Outdoor/Garden Green
        (8,  wht[6], cw[4],  red[4], blu[4]),           # Weekly Shonen White
        (13, org[5], red[3], yel[5], wht[6]),           # Action Manga Tangerine
        (18, nav[5], nav[2], yel[5], pnk[5]),           # Mystery/Cinema Indigo
        (23, crm[6], crm[4], tel[4], org[4]),           # Lifestyle Ivory
    ]
    for mx, bhi, bdk, mst, art in tier2_mags:
        paint_cover(mx, 14, bhi, bdk, mst, art)
    c.hline(3, 26, 18, stl[6]); c.hline(19, 26, 18, stl[4])
    c.hline(2, 26, 19, ced[6]); c.hline(19, 26, 19, ced[5])

    # =========================================================================
    # TIER 3 (Lower Stepped Rack: y=20..25)
    # =========================================================================
    c.rect(3, 20, 26, 24, dw[1])
    tier3_mags = [
        (3,  pnk[5], red[3], yel[5], wht[6]),           # Pop Idol/Manga Pink
        (8,  tel[5], blu[3], wht[6], org[5]),           # Aqua Comics
        (13, yel[5], yel[3], blu[4], red[4]),           # Comic Anthology Yellow
        (18, red[4], dw[3],  wht[6], yel[5]),           # Retro Sento Pictorial
        (23, blu[5], nav[3], yel[5], wht[6]),           # Baseball/News Weekly
    ]
    for mx, bhi, bdk, mst, art in tier3_mags:
        paint_cover(mx, 20, bhi, bdk, mst, art)
    c.hline(3, 26, 24, stl[5]); c.hline(19, 26, 24, stl[4])
    c.hline(2, 26, 25, ced[5])

    # --- Lower Base Plinth w/ Folded Newspapers & Grounded Shadow (y=26..31) ---
    c.rect(3, 26, 26, 27, dw[2])
    # Folded morning newspapers tucked in bottom cubby slot (x=5..13 & x=16..24, y=26..27)
    c.hline(5, 12, 26, wht[6]); c.set(6, 26, blu[4]); c.hline(5, 12, 27, cw[3])
    c.hline(16, 23, 26, crm[6]); c.set(17, 26, red[4]); c.hline(16, 23, 27, crm[4])

    c.hline(2, 28, 28, wood[4]); c.set(1, 28, dw[0]); c.set(29, 28, dw[0])
    c.hline(1, 29, 29, dw[0])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(30, y, core=(y >= 25))
        if y >= 27:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-pb-magazine-rack.png")


# =============================================================================
# 7. jp-ogv2-in-pb-milk-fridge.png (16x32, 1x2)
# Iconic Japanese sento glass-front bottle-milk cooler fridge (牛乳冷蔵庫)
# =============================================================================
def gen_milk_fridge() -> Path:
    c = Canvas(16, 32)
    crm, wht, cw = R["cream"], R["white"], R["coolwhite"]
    blu, nav, gls = R["blue"], R["navy"], R["glass"]
    cha, wood, org, yel, red, stl, kur = (
        R["cha"], R["wood"], R["orange"], R["yellow"], R["red"], R["steel"], R["kuro"]
    )

    # --- Sunlit Cream & Sky-Blue 3/4 Top Condenser Cap (x=1..13, y=2..7 -> 6px deep!) ---
    c.hline(2, 12, 2, blu[1])
    c.vline(1, 3, 28, blu[1])
    c.vline(13, 3, 28, nav[0])

    for y in range(3, 7):
        c.set(2, y, gls[6] if y < 5 else blu[5])        # sky-blue left cap trim
        c.set(11, y, blu[4])
        c.set(12, y, blu[3])                            # 3/4 sky-blue right cap side
        for x in range(3, 11):
            if y == 3:
                col = wht[6] if x < 9 else crm[6]
            elif y in (4, 5) and 5 <= x <= 8:
                # Top condenser heat-vent louver recess
                col = cw[3] if y == 4 else crm[4]
            else:
                col = crm[6] if (x + y < 11) else crm[5]
            c.set(x, y, col)

    # Crisp sunlit front bullnose lip (y=7) & retro sento milk sign header (y=8..9)
    c.set(2, 7, gls[6]); c.hline(3, 9, 7, wht[6]); c.hline(10, 11, 7, crm[6]); c.set(12, 7, blu[3])

    c.hline(2, 11, 8, blu[5]); c.set(12, 8, blu[2])
    c.hline(2, 11, 9, blu[4]); c.set(12, 9, blu[2])
    # Retro red-and-white "牛乳 (Milk)" sign plaque on blue header (x=4..9, y=8..9)
    c.rect(4, 8, 9, 9, wht[6])
    c.set(5, 8, red[4]); c.set(7, 8, red[4]); c.set(8, 9, red[3])

    # --- Insulated Glass Door Frame + 3/4 Sky-Blue Right Cheek (y=10..23) ---
    for y in range(10, 24):
        c.set(2, y, wht[6] if y < 18 else crm[6])       # white left door frame
        c.set(11, y, cw[4] if y < 18 else cw[3])        # right door frame
        c.set(12, y, blu[3] if y < 18 else blu[2])      # 3/4 shaded sky-blue side

    # Vertical chrome door handle on right door stile (x=11, y=15..17)
    c.set(11, 15, wht[6]); c.set(11, 16, stl[6]); c.set(11, 17, stl[3])

    # Clear Chilled Glass Showcase Interior (x=3..10, y=10..23)
    c.rect(3, 10, 10, 23, gls[1])
    c.hline(3, 10, 10, gls[5])                          # frosty chilled top LED tube glow!

    # ROW 1 (y=11..13, wire shelf y=14): 3 Classic WHITE Milk Bottles w/ Blue Caps!
    c.hline(3, 10, 14, gls[5])
    for bx in (3, 6, 9):
        c.set(bx, 11, blu[5])                           # blue foil bottle cap
        c.set(bx, 12, wht[6]); c.set(bx + 1, 12, cw[5]) # plump white milk bottle shoulder
        c.set(bx, 13, wht[6]); c.set(bx + 1, 13, blu[4] if bx == 6 else cw[4])

    # ROW 2 (y=15..17, wire shelf y=18): 3 COFFEE-MILK (Brown) Bottles w/ Red Caps!
    c.hline(3, 10, 18, gls[5])
    for bx in (3, 6, 9):
        c.set(bx, 15, red[4])                           # red foil cap
        c.set(bx, 16, cha[6]); c.set(bx + 1, 16, cha[4])  # rich coffee-milk brown body
        c.set(bx, 17, wht[6] if bx != 9 else cha[5])    # tiny white milk label band
        c.set(bx + 1, 17, wood[4])

    # ROW 3 (y=19..21, bottom shelf y=22..23): 3 FRUIT-MILK (Amber/Gold) Bottles w/ Red & Blue Caps!
    c.hline(3, 10, 22, cw[4])
    c.hline(3, 10, 23, gls[3])
    for idx, bx in enumerate((3, 6, 9)):
        c.set(bx, 19, red[5] if idx != 1 else blu[5])   # red/blue cap
        c.set(bx, 20, yel[5]); c.set(bx + 1, 20, org[4])  # bright fruit-milk amber body
        c.set(bx, 21, org[5]); c.set(bx + 1, 21, org[3])

    # Subtle diagonal chilled-glass reflection glint on upper-left glass
    c.set(3, 10, wht[6]); c.set(4, 10, wht[6]); c.set(3, 11, gls[6])

    # --- Lower Cream/Blue Compressor Apron w/ Vent Grille & Shadow (y=24..31) ---
    c.hline(2, 11, 24, crm[6]); c.set(12, 24, blu[2])
    for y in range(25, 29):
        c.set(2, y, crm[5])
        c.set(11, y, crm[4])
        c.set(12, y, blu[2] if y < 27 else blu[1])
        for x in range(3, 11):
            c.set(x, y, crm[5] if x < 8 else crm[4])

    # Crisp horizontal compressor cooling louver slits (y=25, 27) + blue thermostat pip
    c.hline(3, 9, 25, stl[1])
    c.hline(3, 9, 27, stl[1])
    c.set(10, 25, gls[5])                               # cold indicator lamp

    c.hline(1, 13, 29, nav[0])
    c.set(2, 29, stl[3]); c.set(11, 29, stl[2])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-milk-fridge.png")


# =============================================================================
# 8. jp-ogv2-in-pb-steel-locker.png (16x32, 1x2)
# Public-facility pale-blue/grey steel staff locker w/ louvers, nameplate & padlock
# =============================================================================
def gen_steel_locker() -> Path:
    c = Canvas(16, 32)
    til, kaw, cw, wht, stl, kur = R["tile"], R["kawara"], R["coolwhite"], R["white"], R["steel"], R["kuro"]
    yel, org, blu = R["yellow"], R["orange"], R["blue"]

    # --- Visible Shaded Pale-Blue/Grey 3/4 Roof Plane (x=1..13, y=2..7 -> 6px deep roof) ---
    c.hline(2, 12, 2, til[1])
    c.vline(1, 3, 28, til[1])
    c.vline(13, 3, 28, kur[0])

    for y in range(3, 7):
        c.set(2, y, cw[5])                              # sunlit left roof rim
        c.set(12, y, til[3])                            # shaded right roof rim
        for x in range(3, 12):
            if y == 3:
                col = til[6] if x < 9 else til[5]
            elif y == 5 and 4 <= x <= 9:
                col = til[4]                            # subtle stamped steel roof rib
            else:
                col = til[5] if (x + y < 11) else kaw[5]
            c.set(x, y, col)

    # Small folded blue staff cap / clipboard resting at back-right of roof (x=7..10, y=2..4)
    c.hline(7, 10, 2, wht[6])
    c.hline(7, 10, 3, blu[5]); c.set(10, 3, blu[3])
    c.hline(7, 11, 4, til[3])                           # subtle contact shadow on steel roof

    # Crisp sunlit front roof cornice lip (y=7) & overhang shadow (y=8)
    c.hline(2, 9, 7, cw[5]); c.hline(10, 11, 7, til[6]); c.set(12, 7, til[3])
    c.hline(2, 11, 8, til[2]); c.set(12, 8, til[2])

    # --- Tall Vertical Pale-Blue/Grey Steel Door + 3/4 Right Cheek (y=9..27) ---
    for y in range(9, 28):
        c.set(2, y, cw[5] if y < 18 else til[6])        # sunlit left frame stile
        c.set(11, y, til[4] if y < 18 else til[3])      # right front frame stile
        c.set(12, y, til[2] if y < 19 else til[1])      # 3/4 shaded pale-blue/slate side

        # Recessed tall steel door face (x=3..10)
        for x in range(3, 11):
            if y == 9:
                col = cw[4]                             # top door edge catchlight
            elif y == 27:
                col = til[3]                            # bottom door rail
            elif x == 3:
                col = til[6] if y < 19 else til[5]
            elif x == 10:
                col = kaw[3]                            # door latch-edge seam shadow
            else:
                col = til[5] if (x + y < 25) else kaw[4]
            c.set(x, y, col)

    # Upper Stamped Louver Vents (3 crisp horizontal louvers at y=11, 13, 15 across x=4..9)
    for ly in (11, 13, 15):
        c.hline(4, 9, ly, til[1])
        c.hline(4, 9, ly + 1, cw[5])

    # Stamped Nameplate Slot w/ crisp white staff card (x=5..8, y=17..18)
    c.set(5, 17, til[2]); c.set(6, 17, wht[6]); c.set(7, 17, wht[6]); c.set(8, 17, til[2])
    c.hline(5, 8, 18, til[4])

    # Chrome Padlock Latch & Recessed Handle Pocket (x=8..10, y=19..22)
    c.rect(8, 19, 9, 21, stl[2])                        # recessed handle pocket
    c.set(9, 19, wht[6]); c.set(9, 20, stl[6])          # gleaming chrome latch hasp
    c.set(8, 21, yel[5]); c.set(9, 21, org[4])          # tiny brass padlock body!

    # Lower Stamped Louver Vents (2 slits at y=24, 26 across x=4..9)
    for ly in (24, 26):
        c.hline(4, 9, ly, til[1])
        c.hline(4, 9, ly + 1, til[6])

    # --- Short Steel Locker Feet & Grounded Shadow (y=28..31) ---
    c.hline(2, 12, 28, til[1])
    c.set(2, 29, kur[0]); c.set(3, 29, stl[3])
    c.set(11, 29, stl[2]); c.set(12, 29, kur[0])
    for x in range(4, 11):
        c.shadow(x, 29, core=True)

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-steel-locker.png")


# =============================================================================
# 9. jp-ogv2-in-pb-vending.png (16x32, 1x2)
# Laundromat detergent & fabric-softener box vending machine (cream & teal)
# =============================================================================
def gen_vending() -> Path:
    c = Canvas(16, 32)
    crm, wht, cw = R["cream"], R["white"], R["coolwhite"]
    tel, gls, blu, nav = R["teal"], R["glass"], R["blue"], R["navy"]
    pnk, grn, yel, org, red = R["pink"], R["green"], R["yellow"], R["orange"], R["red"]
    stl, kur = R["steel"], R["kuro"]

    # --- Visible Cream & Teal 3/4 Top Slab (x=1..13, y=2..7 -> 6px deep top) ---
    c.hline(2, 12, 2, tel[0])
    c.vline(1, 3, 28, tel[1])
    c.vline(13, 3, 28, kur[0])

    for y in range(3, 7):
        c.set(2, y, tel[5] if y <= 4 else tel[4])       # left teal top trim
        c.set(11, y, tel[3])
        c.set(12, y, tel[2])                            # 3/4 right teal top trim
        for x in range(3, 11):
            if y == 3:
                col = wht[6] if x < 9 else crm[6]
            elif y == 5 and 5 <= x <= 8:
                col = tel[3] if x < 7 else cw[3]        # top refill hatch seam
            else:
                col = crm[6] if (x + y < 11) else crm[5]
            c.set(x, y, col)

    # Crisp sunlit front bullnose lip (y=7) & teal soap-vending header band (y=8)
    c.set(2, 7, tel[5]); c.hline(3, 9, 7, wht[6]); c.hline(10, 11, 7, crm[6]); c.set(12, 7, tel[2])
    c.hline(2, 11, 8, tel[3]); c.set(12, 8, tel[1])
    c.set(3, 8, wht[6]); c.set(4, 8, gls[6])            # soap bubble emblem pips
    c.hline(6, 9, 8, crm[6])

    # --- Chassis Columns: Cream Left Pillar + 3/4 Teal Right Cheek (y=9..28) ---
    for y in range(9, 21):
        c.set(2, y, crm[6] if y < 15 else crm[5])
    for y in range(9, 28):
        c.set(12, y, tel[2] if y < 19 else tel[1])

    # --- Recessed Glass Display w/ Colorful Laundry Detergent Boxes (x=3..9, y=9..20) ---
    c.rect(3, 9, 9, 20, gls[1])
    c.hline(3, 9, 20, gls[3])

    # Shelf 1 (y=10..11, shelf y=12): Classic Blue Detergent Box + Sakura-Pink Softener Box
    c.hline(3, 9, 12, cw[4])
    c.set(4, 10, wht[6]); c.set(5, 10, blu[5])
    c.set(4, 11, blu[4]); c.set(5, 11, blu[3])
    c.set(7, 10, pnk[5]); c.set(8, 10, wht[6])
    c.set(7, 11, pnk[4]); c.set(8, 11, pnk[3])

    # Shelf 2 (y=13..14, shelf y=15): Herbal Mint Wash Box + Sunny Lemon Bleach Box
    c.hline(3, 9, 15, cw[4])
    c.set(4, 13, tel[5]); c.set(5, 13, wht[6])
    c.set(4, 14, grn[4]); c.set(5, 14, tel[3])
    c.set(7, 13, yel[5]); c.set(8, 13, org[4])
    c.set(7, 14, yel[4]); c.set(8, 14, org[3])

    # Shelf 3 (y=16..17, shelf y=18): Oxy-White Pods + Coral Aroma Softener Sheet Box
    c.hline(3, 9, 18, cw[4])
    c.set(4, 16, wht[6]); c.set(5, 16, gls[6])
    c.set(4, 17, cw[4]);  c.set(5, 17, blu[4])
    c.set(7, 16, org[5]); c.set(8, 16, yel[5])
    c.set(7, 17, red[4]); c.set(8, 17, org[3])

    # Diagonal showcase glass reflection glints
    c.set(3, 10, wht[6]); c.set(4, 9, gls[6]); c.set(3, 13, gls[6])

    # --- Coin Slot & Selection Control Strip (x=10..11, y=9..20) ---
    c.rect(10, 9, 11, 20, kur[2])
    c.set(10, 10, red[4]); c.set(11, 10, grn[5])        # price / in-stock LEDs
    c.set(10, 12, blu[5]); c.set(11, 12, wht[6])        # push buttons
    c.set(10, 14, pnk[4]); c.set(11, 14, wht[6])
    c.set(10, 16, yel[5]); c.set(11, 16, wht[6])
    # Brushed-chrome coin bezel + dark vertical coin slot + return tab (y=18..19)
    c.rect(10, 18, 11, 19, stl[5])
    c.set(11, 18, kur[0])
    c.set(10, 19, org[4])

    # --- Lower Teal Apron & Dispensing Flap (y=21..29) ---
    c.hline(2, 11, 21, crm[6])
    for y in range(22, 28):
        for x in range(2, 12):
            c.set(x, y, tel[3] if x < 7 else tel[2])

    # Recessed pickup bay w/ brushed-chrome dispensing push flap (x=3..10, y=23..26)
    c.rect(3, 23, 10, 26, tel[0])
    c.hline(4, 9, 24, wht[6])
    c.hline(4, 9, 25, cw[4])
    c.set(6, 25, wht[6]); c.set(7, 25, wht[6])
    c.hline(4, 9, 26, stl[3])

    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kur[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-vending.png")


# =============================================================================
# 10. jp-ogv2-in-pb-washer.png (16x32, 1x2)
# Commercial coin-laundry front-load drum washing machine w/ soap tray & coin box
# =============================================================================
def gen_washer() -> Path:
    c = Canvas(16, 32)
    wht, cw, stl, kur = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    blu, nav, gls, grn, yel, org = R["blue"], R["navy"], R["glass"], R["green"], R["yellow"], R["orange"]

    # --- Visible White & Blue 3/4 Top Shelf Surface w/ Soap Tray (x=1..13, y=2..7 -> 6px deep!) ---
    c.hline(2, 12, 2, blu[1])
    c.vline(1, 3, 28, stl[1])
    c.vline(13, 3, 28, kur[0])

    for y in range(3, 7):
        c.set(2, y, blu[5] if y < 5 else blu[4])        # commercial cobalt-blue left top trim
        c.set(11, y, cw[5])
        c.set(12, y, blu[3])                            # 3/4 blue right top trim
        for x in range(3, 11):
            col = wht[6] if (x + y < 11) else cw[5]
            c.set(x, y, col)

    # Recessed Top-Loading Detergent / Softener Soap Tray Lid on Left-Mid Top (x=3..7, y=4..6)
    c.rect(3, 4, 7, 5, cw[3])
    c.hline(4, 6, 4, wht[6])                            # sunlit soap-lid bevel
    c.set(5, 5, blu[5]); c.set(6, 5, gls[6])            # blue soap-compartment pull tab
    c.hline(3, 7, 6, cw[4])
    # Commercial usage guide sticker on top-right (x=9..10, y=4..5)
    c.set(9, 4, blu[4]); c.set(10, 4, yel[5])
    c.set(9, 5, cw[4]);  c.set(10, 5, cw[4])

    # Crisp sunlit front top bullnose lip (y=7)
    c.set(2, 7, blu[5]); c.hline(3, 9, 7, wht[6]); c.hline(10, 11, 7, cw[5]); c.set(12, 7, blu[3])

    # --- Angled Commercial Coin-Slot Control Panel (y=8..11) ---
    c.hline(2, 11, 8, blu[4]); c.set(12, 8, blu[2])
    c.rect(2, 9, 11, 10, nav[2])
    c.set(12, 9, blu[2]); c.set(12, 10, blu[2])
    # Wash-cycle LEDs (left x=3..5), digital timer (mid x=6..7), commercial silver coin-drop box (right x=8..11)
    c.set(3, 9, grn[5]); c.set(4, 9, gls[6]); c.set(5, 9, yel[5])
    c.set(3, 10, blu[5]); c.set(4, 10, blu[4]); c.set(5, 10, cw[4])
    c.rect(6, 9, 7, 10, kur[0]); c.set(6, 9, org[5]); c.set(7, 9, yel[5])
    # Protruding stainless coin-slide / coin-slot module (x=8..11, y=8..10)
    c.rect(8, 8, 11, 10, stl[5])
    c.hline(8, 10, 8, wht[6])
    c.set(10, 9, kur[0]); c.set(10, 10, kur[0])         # vertical 100-yen coin slot!
    c.set(8, 10, org[4])                                # coin return button
    c.hline(2, 11, 11, cw[2]); c.set(12, 11, cw[2])

    # --- White Enamel Body + 3/4 Shaded Right Cheek + Circular Porthole Door (y=12..27) ---
    for y in range(12, 28):
        c.set(2, y, wht[6] if y < 22 else cw[5])
        c.set(11, y, cw[4] if y < 22 else cw[3])
        c.set(12, y, cw[2] if y < 22 else stl[3])       # 3/4 shaded right cabinet cheek
        for x in range(3, 11):
            c.set(x, y, wht[5] if x < 8 else cw[5])

    # Recessed 10x10 Circular Chrome & Glass Porthole Drum Door (x=2..11, y=13..22, center 6.5, 17.5)
    for dy in range(13, 23):
        for dx in range(2, 12):
            dist2 = (dx - 6.5) ** 2 + (dy - 17.5) ** 2
            if dist2 > 22.5:
                continue
            elif dist2 >= 12.5:
                # Heavy brushed-chrome porthole bezel ring
                if dist2 >= 19.0:
                    c.set(dx, dy, stl[2] if dy < 18 else stl[1])
                else:
                    c.set(dx, dy, wht[6] if (dx + dy < 23) else (stl[5] if dx < 8 else stl[3]))
            else:
                # Dark stainless drum + swirling turquoise soapy water & white foam crest!
                if (dx, dy) in ((5, 15), (4, 16)):
                    c.set(dx, dy, wht[6])               # curved glass reflection glint
                elif (dx, dy) in ((6, 15), (5, 16)):
                    c.set(dx, dy, gls[6])
                elif dy <= 17:
                    c.set(dx, dy, gls[0] if (dx + dy) % 2 == 0 else nav[0])
                elif dy == 18:
                    # Swirling white soap-foam wave crest across drum
                    c.set(dx, dy, wht[6] if dx in (4, 5, 7, 8) else gls[6])
                elif dy == 19:
                    c.set(dx, dy, gls[5] if dx < 8 else gls[4])
                else:
                    c.set(dx, dy, gls[4] if dx in (5, 6) else gls[3])

    # Heavy commercial chrome latch handle on right rim (x=11, y=17..18)
    c.set(11, 17, wht[6]); c.set(11, 18, stl[2])

    # Lower stainless bumper band & drain service hatch (y=25..27)
    c.hline(2, 11, 25, blu[4]); c.set(12, 25, blu[2])
    c.hline(2, 11, 26, stl[5])
    c.rect(8, 26, 10, 27, stl[3])

    # --- Heavy Steel Base & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kur[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-pb-washer.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    builders = [
        gen_changer,
        gen_dryer,
        gen_file_cabinet,
        gen_locker,
        gen_lost_found_shelf,
        gen_magazine_rack,
        gen_milk_fridge,
        gen_steel_locker,
        gen_vending,
        gen_washer,
    ]
    for fn in builders:
        p = fn()
        with Image.open(p) as im:
            print(f"Generated {p.name:34s} {im.size[0]}x{im.size[1]} {im.mode}")


if __name__ == "__main__":
    main()
