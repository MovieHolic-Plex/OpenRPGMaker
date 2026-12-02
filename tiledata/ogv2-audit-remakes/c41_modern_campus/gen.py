#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c41_modern_campus + QA redraw.

Generates 5 modern_campus 3/4 top-down interior furniture/appliance remakes (16x32):
  1. mc-ogv2-in-pb-file-cabinet.png    (16x32, 1x2) - 3-drawer metal filing cabinet w/ top folder
  2. mc-ogv2-in-pb-vending.png         (16x32, 1x2) - Laundromat detergent/soap vending machine
  3. mc-ogv2-in-sc-cleaning-locker.png (16x32, 1x2) - Steel & wood-trim classroom mop/broom locker
  4. mc-ogv2-in-sc-copy-machine.png    (16x32, 1x2) - Campus office multifunction photocopier
  5. mc-ogv2-in-sc-med-shelf.png       (16x32, 1x2) - School infirmary glass-front medical cabinet

Plus 1 adversarial QA redraw written directly to c27_cp_sf_tail/pieces/:
  6. sf-ogv2-street-crate-pile.png     (32x16, 2x1) - 3 chunky 3/4 sci-fi metal/polymer cargo crates

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`),
binary alpha 0 or 255 (`av=0`), and material-tinted outlines (`#000000` == 0px).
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
SF_TAIL_PIECES_DIR = REPO_ROOT / "tiledata" / "ogv2-audit-remakes" / "c27_cp_sf_tail" / "pieces"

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

    def save(self, filename: str, out_dir: Path = OUT_DIR) -> Path:
        os.makedirs(out_dir, exist_ok=True)
        out = out_dir / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-in-pb-file-cabinet.png (16x32, 1x2)
# School/office 3/4 3-drawer metal filing cabinet w/ sunlit top lid & folder
# =============================================================================
def gen_file_cabinet() -> Path:
    c = Canvas(16, 32)
    ibu, stl, cw, wht = R["ibushi"], R["steel"], R["coolwhite"], R["white"]
    kuro, blu, nav, org, crm = R["kuro"], R["blue"], R["navy"], R["orange"], R["cream"]

    # --- Sunlit 3/4 Top Lid (x=1..13, y=3..8 -> 5px inner depth + bullnose lip) ---
    c.hline(2, 12, 3, stl[1])          # material-tinted NW rear edge
    c.vline(1, 4, 28, stl[1])          # material-tinted left edge
    c.vline(13, 4, 28, kuro[0])        # shaded right edge

    # 5px deep warm-slate sunlit top plane (y=4..8)
    for y in range(4, 8):
        for x in range(2, 13):
            if y == 4:
                col = cw[5] if x < 9 else ibu[7]
            elif x == 2:
                col = cw[4]
            elif x == 12:
                col = ibu[4]
            else:
                col = ibu[6] if (x + y < 13) else ibu[5]
            c.set(x, y, col)

    # Crisp sunlit front bullnose lip of top lid (y=8) & top lock rail (y=9)
    c.hline(2, 9, 8, cw[5])
    c.hline(10, 12, 8, ibu[6])
    c.hline(2, 12, 9, ibu[2])
    c.set(2, 9, ibu[4])
    c.set(11, 9, cw[5])                # silver plunger cylinder lock at top-right!
    c.set(10, 9, stl[1])

    # --- Small Campus Binder / Folder Resting on Top Lid (x=4..9, y=2..6) ---
    c.hline(5, 10, 6, ibu[3])          # folder contact shadow on steel lid
    c.vline(10, 4, 6, ibu[3])
    c.hline(4, 8, 2, nav[1])           # binder spine rear outline
    c.set(8, 2, org[4])                # coral-orange index tab sticking out
    c.vline(3, 3, 5, nav[1])
    c.rect(4, 3, 8, 4, blu[4])         # classic blue binder cover
    c.hline(4, 7, 3, blu[5])           # sunlit cover highlight
    c.set(4, 4, wht[6])                # spine label sticker
    c.hline(4, 9, 5, wht[6])           # crisp white document sheets peeking out
    c.set(9, 3, cw[4]); c.set(9, 4, wht[6])

    # --- Cabinet Side Stiles (x=2 sunlit, x=12 shaded, y=10..27) ---
    for y in range(10, 28):
        c.set(2, y, ibu[5] if y < 19 else ibu[4])
        c.set(12, y, ibu[3] if y < 19 else ibu[2])

    # --- 3 Shaded Warm-Slate Steel Drawers (y=10..15, 16..21, 22..27) ---
    for idx, y0 in enumerate((10, 16, 22)):
        # Row 0: recessed dark drawer seam
        c.hline(3, 11, y0, kuro[1])
        # Row 1: sunlit top drawer bevel
        c.hline(3, 8, y0 + 1, ibu[6])
        c.hline(9, 11, y0 + 1, ibu[5])

        # Rows 2..5: shaded warm-slate steel drawer face
        for dy in range(2, 6):
            py = y0 + dy
            for x in range(3, 12):
                if dy == 5:
                    col = ibu[3] if x < 10 else ibu[2]
                elif x <= 5:
                    col = ibu[5] if dy < 4 else ibu[4]
                elif x <= 9:
                    col = ibu[4]
                else:
                    col = ibu[3]
                c.set(x, py, col)

        # Row 2: recessed label card slot w/ crisp white/cream index card (x=5..9)
        c.set(5, y0 + 2, stl[2])
        c.set(6, y0 + 2, wht[6] if idx < 2 else crm[6])
        c.set(7, y0 + 2, wht[6] if idx < 2 else crm[5])
        c.set(8, y0 + 2, cw[3] if idx < 2 else crm[3])
        c.set(9, y0 + 2, stl[2])
        c.hline(6, 8, y0 + 3, ibu[3])  # subtle bottom rim of card holder

        # Row 4..5: gleaming chrome pull handle + dark recessed finger pocket
        c.set(5, y0 + 4, stl[4])
        c.set(6, y0 + 4, cw[5])
        c.set(7, y0 + 4, cw[5])
        c.set(8, y0 + 4, stl[6])
        c.set(9, y0 + 4, stl[3])
        c.hline(6, 8, y0 + 5, kuro[1])

    # --- Recessed Steel Kickplate Base & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[3]); c.set(11, 28, stl[2])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("mc-ogv2-in-pb-file-cabinet.png")


# =============================================================================
# 2. mc-ogv2-in-pb-vending.png (16x32, 1x2)
# Dormitory laundromat 3/4 detergent/soap vending machine (cream & sky-blue)
# =============================================================================
def gen_vending() -> Path:
    c = Canvas(16, 32)
    crm, wht, cw = R["cream"], R["white"], R["coolwhite"]
    blu, nav, gls, tel = R["blue"], R["navy"], R["glass"], R["teal"]
    pnk, grn, yel, org, red = R["pink"], R["green"], R["yellow"], R["orange"], R["red"]
    stl, kuro = R["steel"], R["kuro"]

    # --- Cream & Sky-Blue 3/4 Top Slab (x=1..13, y=2..7 -> 5px deep inner slab) ---
    c.hline(2, 11, 2, nav[1])
    c.set(12, 2, blu[1])
    c.vline(1, 3, 28, nav[1])
    c.vline(13, 3, 28, nav[0])

    for y in range(3, 7):
        c.set(2, y, gls[6] if y <= 4 else blu[5])   # sky-blue left top trim
        c.set(11, y, blu[4])                        # sky-blue right top trim
        c.set(12, y, blu[3])
        for x in range(3, 11):
            if y == 3:
                col = wht[6] if x < 9 else crm[6]
            elif y == 5 and 5 <= x <= 8:
                col = blu[4] if x < 7 else cw[3]    # neat top service hatch seam
            else:
                col = crm[6] if (x + y < 11) else crm[5]
            c.set(x, y, col)

    # Crisp sunlit front bullnose lip (y=7) & sky-blue header band (y=8)
    c.set(2, 7, gls[6])
    c.hline(3, 9, 7, wht[6])
    c.hline(10, 11, 7, crm[6])
    c.set(12, 7, blu[3])

    c.hline(2, 11, 8, blu[4])
    c.set(12, 8, blu[2])
    c.set(4, 8, wht[6]); c.set(5, 8, gls[6])        # soap-bubble logo pips
    c.hline(7, 9, 8, crm[6])

    # --- Chassis Columns (y=9..28): Cream Left Pillar + 3/4 Sky-Blue Right Cheek ---
    for y in range(9, 21):
        c.set(2, y, crm[6] if y < 15 else crm[5])
    for y in range(9, 28):
        c.set(12, y, blu[3] if y < 19 else blu[2])

    # --- Clear Display Glass w/ Mini Soap & Fabric-Softener Boxes (x=3..9, y=9..20) ---
    c.rect(3, 9, 9, 20, gls[1])
    c.hline(3, 9, 20, gls[3])

    # Row 1 (y=10..11, shelf y=12): Blue detergent box + Pink fabric-softener box
    c.hline(3, 9, 12, cw[4])
    c.set(4, 10, wht[6]); c.set(5, 10, blu[5])
    c.set(4, 11, blu[4]); c.set(5, 11, blu[3])
    c.set(7, 10, pnk[5]); c.set(8, 10, wht[6])
    c.set(7, 11, pnk[4]); c.set(8, 11, pnk[3])

    # Row 2 (y=13..14, shelf y=15): Mint-green herbal soap + Yellow/orange stain pods
    c.hline(3, 9, 15, cw[4])
    c.set(4, 13, tel[5]); c.set(5, 13, grn[5])
    c.set(4, 14, grn[4]); c.set(5, 14, tel[3])
    c.set(7, 13, yel[5]); c.set(8, 13, org[4])
    c.set(7, 14, yel[4]); c.set(8, 14, org[3])

    # Row 3 (y=16..17, shelf y=18): White dryer-sheet box + Coral oxy-wash box
    c.hline(3, 9, 18, cw[4])
    c.set(4, 16, wht[6]); c.set(5, 16, gls[6])
    c.set(4, 17, cw[3]);  c.set(5, 17, blu[4])
    c.set(7, 16, org[5]); c.set(8, 16, wht[6])
    c.set(7, 17, org[4]); c.set(8, 17, red[3])

    # Crisp diagonal display-glass reflection glints
    c.set(3, 10, wht[6]); c.set(4, 9, gls[6])
    c.set(3, 13, gls[6]); c.set(6, 9, gls[5])

    # --- Coin Slot & Selection Control Strip (x=10..11, y=9..20) ---
    c.rect(10, 9, 11, 20, kuro[2])
    c.set(10, 10, gls[6]); c.set(11, 10, tel[4])    # mini LED price readout
    c.set(10, 11, gls[4]); c.set(11, 11, tel[3])
    c.set(10, 13, blu[5]); c.set(11, 13, cw[4])     # selection buttons
    c.set(10, 15, pnk[4]); c.set(11, 15, cw[4])
    c.set(10, 17, grn[4]); c.set(11, 17, cw[4])
    # Chrome coin bezel + dark vertical coin slot + yellow return lever
    c.rect(10, 18, 11, 19, stl[5])
    c.set(11, 18, kuro[0])                          # coin insertion slit
    c.set(10, 19, yel[4])                           # coin return tab

    # --- Lower Apron & Chrome Dispensing Flap (y=21..29) ---
    c.hline(2, 11, 21, wht[6])                      # crisp cream-white waist trim
    for y in range(22, 28):
        for x in range(2, 12):
            c.set(x, y, blu[4] if x < 6 else blu[3])

    # Recessed pickup bay w/ brushed chrome push flap & pull bar (x=3..10, y=23..26)
    c.rect(3, 23, 10, 26, nav[0])
    c.hline(4, 9, 24, wht[6])
    c.hline(4, 9, 25, cw[4])
    c.set(6, 25, wht[6]); c.set(7, 25, wht[6])      # gleaming chrome flap pull
    c.hline(4, 9, 26, stl[3])

    # Recessed steel base & grounded shadow (y=28..31)
    c.hline(2, 12, 28, stl[1])
    c.set(2, 28, stl[4]); c.set(11, 28, stl[3])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("mc-ogv2-in-pb-vending.png")


# =============================================================================
# 3. mc-ogv2-in-sc-cleaning-locker.png (16x32, 1x2)
# Campus classroom 3/4 steel & wood-trim mop/broom locker w/ rag & spray bottle
# =============================================================================
def gen_cleaning_locker() -> Path:
    c = Canvas(16, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    kaw, stl, cw, wht, kuro = R["kawara"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    yel, blu, gls, tel, grn = R["yellow"], R["blue"], R["glass"], R["teal"], R["green"]

    # --- Flat Wood-Trimmed 3/4 Top Surface (x=1..13, y=3..8 -> 5px deep top) ---
    c.hline(2, 12, 3, dw[1])
    c.vline(1, 4, 28, dw[0])
    c.vline(13, 4, 28, kuro[0])

    for y in range(4, 8):
        for x in range(2, 13):
            if y == 4 or y == 7:
                col = ced[6] if x < 9 else ced[5]
            elif x == 2:
                col = ced[6]
            elif x == 12:
                col = wood[4]
            else:
                col = ced[5] if x < 8 else wood[6]
            c.set(x, y, col)
    c.hline(2, 12, 8, dw[1])                        # crisp top overhang shadow

    # Prop 1 on Top: Small Folded Yellow Microfiber Cleaning Rag (x=3..5, y=4..5)
    c.set(3, 4, yel[5]); c.set(4, 4, yel[5]); c.set(5, 4, yel[4])
    c.set(3, 5, yel[4]); c.set(4, 5, yel[3]); c.set(5, 5, yel[2])
    c.set(6, 5, wood[3]); c.hline(4, 6, 6, wood[3]) # rag contact shadow

    # Prop 2 on Top: Upright Trigger Spray Bottle (x=8..10, y=1..5)
    c.set(8, 1, wht[6]); c.set(9, 1, blu[5]); c.set(10, 1, blu[3])  # trigger sprayer head
    c.set(8, 2, gls[6]); c.set(9, 2, wht[6])                        # spray nozzle & neck
    c.set(8, 3, tel[5]); c.set(9, 3, tel[4]); c.set(10, 3, tel[2])  # cyan cleaner bottle
    c.set(8, 4, tel[5]); c.set(9, 4, wht[6]); c.set(10, 4, tel[2])  # white bottle label
    c.set(8, 5, tel[4]); c.set(9, 5, tel[3]); c.set(10, 5, tel[1])
    c.hline(9, 11, 6, wood[3])                                      # bottle shadow

    # --- Warm Wood-Trim Outer Frame Stiles (x=2, x=12, y=9..27) ---
    for y in range(9, 27):
        c.set(2, y, ced[5] if y < 18 else wood[5])
        c.set(12, y, wood[4] if y < 18 else wood[3])
    c.hline(2, 8, 27, wood[4])
    c.hline(9, 12, 27, wood[3])

    # --- Double Narrow Painted-Steel Locker Doors (x=3..6 & x=8..11, y=9..26) ---
    c.vline(7, 9, 26, kuro[1])                      # center double-door seam
    for y in range(9, 27):
        # Left narrow door (x=3..6)
        for x in range(3, 7):
            if y == 9:
                col = kaw[6]
            elif y == 26:
                col = kaw[2]
            elif x == 3:
                col = kaw[6] if y < 19 else kaw[5]
            else:
                col = kaw[5] if y < 18 else kaw[4]
            c.set(x, y, col)
        # Right narrow door (x=8..11)
        for x in range(8, 12):
            if y == 9:
                col = kaw[5]
            elif y == 26:
                col = kaw[2]
            elif x == 8:
                col = kaw[5] if y < 18 else kaw[4]
            elif x == 11:
                col = kaw[2]
            else:
                col = kaw[4] if y < 18 else kaw[3]
            c.set(x, y, col)

    # Top Louver Vents on both narrow doors (y=11, 13, 15)
    for vy in (11, 13, 15):
        c.hline(4, 5, vy, kuro[1])
        c.hline(4, 5, vy + 1, kaw[6])
        c.hline(9, 10, vy, kuro[1])
        c.hline(9, 10, vy + 1, kaw[5])

    # Small classroom duty roster sticker on left door (x=4..5, y=17)
    c.set(4, 17, grn[4]); c.set(5, 17, wht[6])

    # Vertical Chrome Door Handles flanking center seam (x=6 & x=8, y=19..21)
    c.set(6, 19, wht[6]); c.set(6, 20, cw[4]); c.set(6, 21, stl[3])
    c.set(8, 19, wht[6]); c.set(8, 20, cw[4]); c.set(8, 21, stl[3])

    # Lower door stiffener groove (y=24)
    c.hline(4, 5, 24, kaw[3])
    c.hline(9, 10, 24, kaw[2])

    # --- Clean Recessed Base & Grounded Shadow (y=28..31) ---
    c.hline(2, 12, 28, kuro[1])
    c.set(2, 28, stl[4]); c.set(3, 28, stl[2])
    c.set(11, 28, stl[2]); c.set(12, 28, stl[1])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("mc-ogv2-in-sc-cleaning-locker.png")


# =============================================================================
# 4. mc-ogv2-in-sc-copy-machine.png (16x32, 1x2)
# Classic campus office 3/4 multifunction photocopier w/ ADF, LCD, side tray & casters
# =============================================================================
def gen_copy_machine() -> Path:
    c = Canvas(16, 32)
    wht, cw, stl, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    gls, tel, grn, org, blu = R["glass"], R["teal"], R["green"], R["orange"], R["blue"]

    # --- Sloped White/Silver Top Automatic Document Feeder (ADF) (x=3..14, y=2..6) ---
    c.hline(4, 10, 2, cw[1])
    c.hline(11, 13, 3, cw[1])
    c.vline(3, 3, 10, stl[2])
    c.vline(14, 4, 27, kuro[0])

    # Raised sloped white ADF cover (x=4..9, y=3..5) + document feed tray (x=10..13)
    c.hline(4, 8, 3, wht[6])
    c.set(9, 3, cw[4]); c.set(10, 3, cw[3])
    c.hline(4, 8, 4, cw[5])
    c.set(4, 4, wht[6])
    c.set(9, 4, stl[2])                             # dark ADF scanner feed throat
    c.hline(10, 12, 4, wht[6])                      # white sheet loaded in ADF feeder
    c.set(13, 4, cw[3])

    c.hline(4, 8, 5, cw[4])
    c.set(9, 5, gls[5])                             # scanner slit glint
    c.hline(10, 13, 5, cw[3])
    c.hline(4, 13, 6, cw[2])                        # ADF step shadow onto platen lid

    # --- Scanner Lid & Angled LCD Control Keypad (x=3..13, y=7..9) ---
    c.rect(4, 7, 7, 8, cw[5])
    c.hline(4, 7, 7, wht[6])
    # Angled dark-slate operator keypad & glowing cyan LCD + green START button (x=8..13)
    c.rect(8, 7, 13, 8, kuro[2])
    c.set(8, 7, gls[6]); c.set(9, 7, gls[5]); c.set(10, 7, tel[4])  # glowing LCD screen
    c.set(8, 8, gls[5]); c.set(9, 8, tel[4]); c.set(10, 8, tel[3])
    c.set(11, 7, cw[4]); c.set(12, 7, cw[4])                        # numeric keys
    c.set(11, 8, org[4])                                            # orange stop/clear key
    c.set(12, 8, grn[5])                                            # bright green copy key!

    # Crisp scanner platen front bullnose lip (y=9..10)
    c.hline(3, 7, 9, wht[6])
    c.hline(8, 13, 9, stl[4])
    c.hline(3, 9, 10, cw[4])
    c.hline(10, 13, 10, cw[3])
    c.hline(3, 13, 11, kuro[1])                     # scanner-to-body shadow gap

    # --- Protruding Left Side Paper Output Tray w/ Peeking White Sheets (x=0..2, y=11..16) ---
    c.set(1, 11, cw[1]); c.set(2, 11, cw[1])
    c.set(0, 12, stl[2]); c.set(1, 12, wht[6]); c.set(2, 12, wht[6])  # bright white sheets!
    c.set(0, 13, stl[2]); c.set(1, 13, wht[6]); c.set(2, 13, cw[5])
    c.set(0, 14, kuro[2]); c.set(1, 14, kuro[3]); c.set(2, 14, kuro[2])  # angled dark grey tray
    c.hline(0, 2, 15, kuro[1])
    c.hline(1, 2, 16, kuro[0])

    # --- Recessed Internal Output Cavity w/ Printed Sheet (x=3..13, y=12..16) ---
    c.vline(2, 12, 27, stl[2])                      # left chassis outline below tray
    c.rect(3, 12, 4, 15, cw[5])                     # sunlit left scanner support pillar
    c.rect(5, 12, 12, 15, kuro[1])                  # deep charcoal belly output bay
    c.hline(5, 12, 15, kuro[2])
    c.hline(6, 10, 14, wht[6])                      # fresh white copy sheet in belly tray
    c.set(10, 14, cw[4])
    c.vline(13, 12, 26, cw[2])                      # shaded 3/4 right cheek

    # Mid-chassis bridge fascia (y=16)
    c.hline(3, 9, 16, cw[5])
    c.hline(10, 13, 16, cw[3])
    c.set(5, 16, cw[2]); c.set(11, 16, cw[2])

    # --- Twin Front Paper-Cassette Drawers (y=17..21 & y=22..26) ---
    for idx, y0 in enumerate((17, 22)):
        c.hline(3, 12, y0, stl[2])                  # recessed cassette seam
        c.hline(3, 9, y0 + 1, wht[6] if idx == 0 else wht[5])
        c.hline(10, 12, y0 + 1, cw[4])
        for dy in (2, 3):
            c.hline(3, 8, y0 + dy, cw[4])
            c.hline(9, 12, y0 + dy, cw[3])
        c.hline(3, 12, y0 + 4, cw[2])

        # Paper size badge (A4 blue / A3 amber), center recessed pull, & paper gauge
        c.set(4, y0 + 2, blu[4] if idx == 0 else org[4])
        c.hline(7, 9, y0 + 2, stl[2])               # recessed dark grip pocket
        c.hline(7, 9, y0 + 3, wht[6])               # lower pocket catchlight
        c.set(11, y0 + 2, tel[4]); c.set(11, y0 + 3, stl[2])  # paper level window

    # --- Undercarriage, Caster Wheels & Grounded Floor Shadow (y=27..31) ---
    c.hline(3, 13, 27, kuro[2])
    c.hline(6, 10, 28, kuro[0])                     # dark gap between casters
    # Left swivel caster wheel (x=4..5, y=28..29)
    c.set(4, 28, stl[5]); c.set(5, 28, stl[3])
    c.set(4, 29, kuro[1]); c.set(5, 29, stl[2])
    # Right swivel caster wheel (x=11..12, y=28..29)
    c.set(11, 28, stl[4]); c.set(12, 28, stl[2])
    c.set(11, 29, kuro[1]); c.set(12, 29, stl[1])

    for x in range(3, 15):
        c.shadow(x, 29, core=(4 <= x <= 13))
        c.shadow(x, 30, core=(4 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 31, core=False)
    for y in range(23, 30):
        c.shadow(15, y, core=(y >= 26))

    return c.save("mc-ogv2-in-sc-copy-machine.png")


# =============================================================================
# 5. mc-ogv2-in-sc-med-shelf.png (16x32, 1x2)
# School infirmary 3/4 white glass-front medical cabinet w/ top first-aid box
# =============================================================================
def gen_med_shelf() -> Path:
    c = Canvas(16, 32)
    wht, cw, kaw, stl, kuro = R["white"], R["coolwhite"], R["kawara"], R["steel"], R["kuro"]
    gls, tel, blu, grn = R["glass"], R["teal"], R["blue"], R["green"]
    org, fw, red, crm, pnk = R["orange"], R["floorwood"], R["red"], R["cream"], R["pink"]

    # --- Shaded White 3/4 Top Roof Plane (x=1..13, y=3..8 -> 5px deep roof) ---
    c.hline(2, 12, 3, cw[0])
    c.vline(1, 4, 28, kaw[1])
    c.vline(13, 4, 28, kaw[0])

    for y in range(4, 7):
        c.set(2, y, wht[6])                         # sunlit left roof bevel
        c.set(12, y, cw[2])                         # shaded right roof bevel
        for x in range(3, 12):
            if y == 4:
                col = cw[3]
            else:
                col = cw[4] if x < 7 else cw[3]     # shaded top plane so white kit pops!
            c.set(x, y, col)

    c.hline(2, 9, 7, wht[6])                        # crisp sunlit front cornice lip
    c.hline(10, 12, 7, cw[5])
    c.hline(2, 12, 8, cw[1])                        # cornice overhang shadow

    # --- Small First-Aid Box Resting on Top Roof (x=6..10, y=1..5) ---
    c.hline(7, 8, 1, kaw[2])                        # kit carry handle
    c.hline(6, 8, 2, red[4])                        # crimson-red first-aid lid rim
    c.hline(9, 10, 2, red[3])
    c.rect(6, 3, 10, 5, wht[6])                     # clean white kit body
    c.vline(6, 3, 5, cw[2])
    c.vline(10, 3, 5, cw[3])
    c.set(8, 4, red[3])                             # tiny red cross pip on top box
    c.hline(7, 11, 6, cw[2])                        # roof contact shadow

    # --- Upper Double Glass Doors (x=2..12, y=9..19) ---
    for y in range(9, 28):
        c.set(2, y, wht[6] if y < 20 else cw[5])    # crisp white left cabinet stile
        c.set(12, y, cw[3] if y < 20 else cw[2])    # shaded right cabinet stile

    # Glass showcase interior: Left pane (x=3..6), Center mullion (x=7), Right pane (x=8..11)
    c.rect(3, 9, 6, 19, gls[2])
    c.rect(8, 9, 11, 19, gls[1])
    c.vline(7, 9, 19, cw[3])                        # center white double-door mullion
    c.set(7, 9, wht[6]); c.set(7, 19, cw[4])

    # Shelf 1 (y=10..13, glass shelf y=14): Amber medicine bottles + Antiseptic bottles
    c.hline(3, 6, 14, gls[5])
    c.hline(8, 11, 14, gls[4])
    # Amber bottle 1 (x=3..4, y=10..13)
    c.set(3, 10, wht[6])                            # white screw cap
    c.set(3, 11, org[5]); c.set(4, 11, fw[3])
    c.set(3, 12, wht[6]); c.set(4, 12, org[3])      # white Rx label on amber glass
    c.set(3, 13, org[4]); c.set(4, 13, fw[2])
    # Amber bottle 2 (x=5..6, y=11..13)
    c.set(5, 11, cw[5])
    c.set(5, 12, org[5]); c.set(6, 12, org[3])
    c.set(5, 13, org[4]); c.set(6, 13, fw[2])
    # Green & cobalt-blue medicine bottles in right pane (x=8..11, y=10..13)
    c.set(8, 10, wht[6])
    c.set(8, 11, grn[4]); c.set(9, 11, grn[2])
    c.set(8, 12, crm[6]); c.set(9, 12, grn[3])
    c.set(8, 13, grn[3]); c.set(9, 13, grn[1])
    c.set(10, 11, cw[5])
    c.set(10, 12, blu[4]); c.set(11, 12, blu[2])
    c.set(10, 13, blu[3]); c.set(11, 13, blu[1])

    # Shelf 2 (y=15..18): Neat white bandage rolls (left) + Red-Cross kit inside (right)
    # Bandage & gauze rolls (x=3..6, y=16..18)
    c.set(3, 16, wht[6]); c.set(4, 16, cw[5])
    c.set(3, 17, tel[4]); c.set(4, 17, tel[3])      # sterile aqua wrapper band
    c.set(3, 18, wht[6]); c.set(4, 18, cw[4])
    c.set(5, 17, crm[6]); c.set(6, 17, cw[4])
    c.set(5, 18, wht[6]); c.set(6, 18, cw[3])

    # White Red-Cross medical kit inside right pane (x=8..11, y=15..18)
    c.rect(8, 15, 10, 18, wht[6])
    c.vline(11, 15, 18, cw[4])
    c.hline(8, 11, 18, cw[4])
    # Crisp 5-pixel crimson Red Cross (+) centered at (9, 16)
    c.set(9, 15, red[3])
    c.set(8, 16, red[3]); c.set(9, 16, red[4]); c.set(10, 16, red[3])
    c.set(9, 17, red[3])

    # Glass door specular reflection glints + chrome door knobs at y=15
    c.set(3, 9, gls[6]); c.set(4, 9, gls[6]); c.set(3, 11, gls[6])
    c.set(8, 9, gls[5])
    c.set(6, 15, stl[5]); c.set(8, 15, stl[5])

    # --- Mid Waist Ledge & Lower Twin White Drawers (y=20..27) ---
    c.hline(2, 10, 20, wht[6])
    c.hline(11, 12, 20, cw[4])

    for idx, y0 in enumerate((21, 24)):
        c.hline(3, 11, y0, cw[1])                   # drawer seam
        c.hline(3, 8, y0 + 1, wht[6] if idx == 0 else wht[5])
        c.hline(9, 11, y0 + 1, cw[5] if idx == 0 else cw[4])
        c.hline(3, 8, y0 + 2, cw[4])
        c.hline(9, 11, y0 + 2, cw[3])
        # Label pip + chrome drawer handle
        c.set(4, y0 + 1, tel[4] if idx == 0 else pnk[4])
        c.set(6, y0 + 1, stl[4]); c.set(7, y0 + 1, wht[6]); c.set(8, y0 + 1, cw[3])
        c.hline(6, 8, y0 + 2, cw[1])
    c.hline(2, 12, 27, cw[3])

    # --- Recessed Clinical Plinth & Grounded Floor Shadow (y=28..31) ---
    c.hline(4, 10, 28, kaw[1])
    c.set(2, 28, cw[4]); c.set(3, 28, cw[3])
    c.set(11, 28, cw[2]); c.set(12, 28, cw[1])
    c.hline(1, 13, 29, kaw[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("mc-ogv2-in-sc-med-shelf.png")


# =============================================================================
# 6. sf-ogv2-street-crate-pile.png (32x16, 2x1) [QA RE-DRAW FIX -> c27_cp_sf_tail]
# 3 chunky 3/4 sci-fi metal/polymer cargo crates (gunmetal-slate, olive-steel,
# warm rust-orange) w/ 35-45% beveled ribbed lids, hazard stripe & clasps
# =============================================================================
def gen_street_crate_pile() -> Path:
    c = Canvas(32, 16)
    stl, kaw, til, cw, kuro = R["steel"], R["kawara"], R["tile"], R["coolwhite"], R["kuro"]
    moss, org, cha, fw = R["moss"], R["orange"], R["cha"], R["floorwood"]
    yel, gls, asp = R["yellow"], R["glass"], R["asphalt"]

    # --- Grounded Floor Shadow Base (y=13..15) ---
    c.rect(2, 13, 30, 14, kuro[0])
    c.rect(10, 14, 24, 15, kuro[0])
    c.hline(25, 29, 15, asp[0])
    c.hline(3, 9, 15, asp[0])
    c.set(1, 13, asp[0]); c.set(31, 14, asp[0])

    # =========================================================================
    # CRATE A (Left-Rear: x=1..15, y=0..13 -> 15x14px Gunmetal-Slate Cargo Crate)
    # Beveled 3/4 lid y=1..6 (6px = 43% of crate height!)
    # =========================================================================
    c.rect(1, 1, 15, 13, kuro[0])
    c.hline(2, 14, 0, stl[1])                       # chamfered NW outline
    c.vline(1, 1, 12, stl[1])

    # Bright beveled gunmetal-slate 3/4 top lid (y=1..5)
    c.rect(2, 1, 14, 5, stl[5])
    c.hline(2, 13, 1, cw[4])                        # sunlit NW lid edge
    c.vline(2, 1, 5, stl[6])
    c.rect(4, 2, 12, 4, kaw[4])                     # recessed slate lid deck
    # Recessed cross-ribs across lid (x=6, 8, 10)
    for rx in (6, 8, 10):
        c.vline(rx, 2, 4, stl[6])
        c.vline(rx + 1, 2, 4, til[2])
    # 4 Reinforced lid corner bumpers
    c.rect(2, 1, 3, 2, stl[6]); c.set(2, 1, cw[5])
    c.rect(13, 1, 14, 2, stl[4])
    c.rect(2, 4, 3, 5, stl[6]); c.set(3, 5, stl[4])
    c.rect(13, 4, 14, 5, stl[3])
    c.hline(4, 12, 5, stl[6])                       # crisp sunlit front lid bevel

    # Shaded front vertical face (y=6..12)
    c.hline(2, 14, 6, kuro[0])                      # dark gasket seam
    c.rect(2, 7, 3, 12, stl[4])                     # left gunmetal corner bumper
    c.vline(2, 7, 11, stl[5])
    c.rect(13, 7, 14, 12, stl[2])                   # right bumper
    c.rect(4, 7, 12, 12, til[2])                    # recessed gunmetal-blue front bay
    c.hline(4, 12, 7, til[1])

    # Yellow-black diagonal hazard stripe across Crate A front (x=4..10, y=9..10)
    for sx in range(4, 11):
        c.set(sx, 9, yel[4] if (sx % 2 == 0) else kuro[0])
        c.set(sx, 10, yel[3] if ((sx + 1) % 2 == 0) else kuro[0])

    # Metallic lid latch clasp & cyan status pip
    c.rect(7, 5, 8, 8, stl[1])
    c.set(7, 6, cw[5]); c.set(8, 6, stl[5])
    c.set(7, 7, stl[4])
    c.set(5, 11, gls[6])                            # glowing cyan LED
    c.hline(2, 4, 13, stl[2])                       # reinforced skid foot

    # =========================================================================
    # CRATE B (Right-Rear: x=16..30, y=1..13 -> 15x13px Olive-Steel Polymer Crate)
    # Beveled 3/4 lid y=2..6 (5px = 38.5% of crate height!)
    # =========================================================================
    c.rect(16, 2, 30, 13, kuro[0])
    c.hline(17, 29, 1, moss[0])                     # material-tinted dark olive outline

    # Bright beveled olive-steel 3/4 top lid (y=2..6)
    c.rect(17, 2, 29, 6, moss[4])
    c.hline(17, 28, 2, moss[5])                     # sunlit olive NW edge
    c.vline(17, 2, 6, moss[5])
    c.rect(19, 3, 27, 5, moss[3])                   # recessed olive lid deck
    # Recessed cross-ribs on Crate B lid (x=21, 24, 26)
    for rx in (21, 24, 26):
        c.vline(rx, 3, 5, moss[5])
        c.vline(rx + 1, 3, 5, moss[1])
    # Gunmetal corner bumpers on olive lid
    c.rect(17, 2, 18, 3, stl[5]); c.set(17, 2, cw[5])
    c.rect(28, 2, 29, 3, stl[4])
    c.rect(17, 5, 18, 6, stl[5])
    c.rect(28, 5, 29, 6, stl[3])
    c.hline(19, 27, 6, moss[5])                     # crisp front lid bevel

    # Shaded olive-steel front vertical face (y=7..12)
    c.hline(17, 29, 7, moss[0])                     # dark gasket seam
    c.rect(17, 8, 18, 12, stl[3])                   # left steel bumper
    c.rect(28, 8, 29, 12, stl[2])                   # right shaded steel bumper
    c.vline(29, 8, 12, stl[1])
    c.rect(19, 8, 27, 12, moss[1])                  # deep shaded olive hull
    c.hline(19, 27, 8, moss[0])
    c.rect(23, 9, 27, 11, moss[2])
    # Metallic clasp on visible right half + amber indicator LED & stencil
    c.rect(25, 6, 26, 9, stl[1])
    c.set(25, 7, cw[5]); c.set(26, 7, stl[4])
    c.set(25, 8, stl[4])
    c.set(27, 10, org[5])                           # amber lock pip
    c.hline(24, 26, 11, moss[4])                    # olive cargo stencil bar
    c.hline(27, 29, 13, stl[2])                     # right skid foot

    # =========================================================================
    # CRATE C (Foreground Wedged: x=10..22, y=5..14 -> 13x10px Rust-Orange Crate)
    # Casts occlusion shadow onto Crates A & B; beveled lid y=6..9 (4px = 40% H!)
    # =========================================================================
    # Occlusion shadow cast onto A (left/top) & B (right/top)
    c.vline(9, 6, 13, kuro[0])
    c.vline(23, 7, 13, kuro[0])
    c.hline(10, 22, 4, kuro[1])

    c.rect(10, 6, 22, 14, kuro[0])
    c.hline(11, 21, 5, cha[1])                      # chamfered rust-umber top outline

    # Prominent bright beveled warm rust-orange 3/4 top lid (y=6..9)
    c.rect(11, 6, 21, 9, org[4])
    c.hline(11, 20, 6, org[5])                      # sunlit amber-orange NW edge
    c.vline(11, 6, 9, org[5])
    c.rect(13, 7, 19, 8, org[3])                    # recessed rust lid deck
    # Recessed cross-ribs on Crate C lid (x=14, 17)
    for rx in (14, 17):
        c.vline(rx, 7, 8, org[5])
        c.vline(rx + 1, 7, 8, fw[2])
    # Steel corner bumper caps on Crate C lid
    c.set(11, 6, cw[5]); c.set(12, 6, stl[5])
    c.set(20, 6, stl[4]); c.set(21, 6, stl[3])
    c.set(11, 9, stl[5]); c.set(12, 9, stl[4])
    c.set(20, 9, stl[4]); c.set(21, 9, stl[2])
    c.hline(13, 19, 9, org[5])                      # bright front lid lip

    # Shaded rust-orange front vertical face (y=10..13)
    c.hline(11, 21, 10, cha[0])                     # dark gasket seam
    c.vline(11, 11, 13, stl[4])                     # left steel corner bumper
    c.vline(12, 11, 13, stl[3])
    c.vline(20, 11, 13, stl[2])                     # right steel corner bumper
    c.vline(21, 11, 13, stl[1])
    c.rect(13, 11, 19, 13, org[2])                  # shaded rust-orange hull
    c.hline(13, 19, 13, org[1])

    # Central metallic latch clasp bridging lid & front + caution ticks + cyan LED
    c.rect(15, 9, 17, 12, stl[1])
    c.set(16, 9, cw[5])
    c.set(16, 10, stl[6]); c.set(16, 11, stl[4])
    c.set(13, 12, yel[4]); c.set(14, 12, kuro[0])   # yellow-black hazard tick
    c.set(18, 12, gls[6])                           # glowing cyan LED pip
    # Reinforced steel skid feet at y=14
    c.hline(11, 13, 14, stl[3])
    c.hline(19, 21, 14, stl[2])

    return c.save("sf-ogv2-street-crate-pile.png", out_dir=SF_TAIL_PIECES_DIR)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(SF_TAIL_PIECES_DIR, exist_ok=True)
    outputs = [
        gen_file_cabinet(),
        gen_vending(),
        gen_cleaning_locker(),
        gen_copy_machine(),
        gen_med_shelf(),
        gen_street_crate_pile(),
    ]
    for p in outputs:
        print(f"Wrote {p.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
