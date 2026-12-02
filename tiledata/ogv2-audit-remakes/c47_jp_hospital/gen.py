#!/usr/bin/env python3
"""1-pass Carbon Medium (object-gen-v2) generator for c47_jp_hospital.

Authors all 10 jp_city Japanese hospital & clinic interior remake sprites
in crisp 16px-grid 3/4 top-down perspective:
  1. jp-ogv2-in-hs-aed.png            (16x32, 1x2) - AED defibrillator cabinet w/ strobe & heart-bolt unit
  2. jp-ogv2-in-hs-drug-drawers.png   (32x48, 2x3) - Glass-top apothecary drug drawer cabinet
  3. jp-ogv2-in-hs-overbed-table.png  (16x32, 1x2) - Rolling overbed tray table w/ cup & clipboard
  4. jp-ogv2-in-hs-patient-locker.png (16x32, 1x2) - Bedside wooden-cream patient locker w/ tissue & cup
  5. jp-ogv2-in-hs-sharps-bin.png     (16x16, 1x1) - Yellow biohazard sharps disposal bin w/ red/white lid
  6. jp-ogv2-in-hs-stretcher.png      (32x32, 2x2) - Modern rolling hospital gurney w/ sky-blue mattress
  7. jp-ogv2-in-hs-toy-shelf.png      (32x32, 2x2) - Pediatric birch toy & picture-book shelf w/ plush bear
  8. jp-ogv2-in-hp-stretcher.png      (32x16, 2x1) - Weathered ward compact rolling stretcher
  9. jp-ogv2-in-hp-chart-rack.png     (32x32, 2x2) - Medical-record chart binder shelf rack
 10. jp-ogv2-in-hp-item-locker.png    (16x32, 1x2) - Weathered dented steel clinic locker (ajar door)

Hard invariants enforced:
- Locked palette `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`)
- Binary alpha 0 or 255 (`av=0`)
- Zero pure black (`#000000` == 0px) and material-tinted 3/4 contours (no harsh black outlines)
- Broad visible 3/4 top planes (4-6px+ cabinet roofs, broad mattress/tabletop surfaces)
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

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}: {s}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly using locked fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, core: bool = True) -> None:
        """Paint 2-tone opaque ground contact shadow onto transparent pixels."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if core else R["asphalt"][0]

    def save(self, filename: str) -> Path:
        os.makedirs(OUT_DIR, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-hs-aed.png (16x32, 1x2)
# Japanese AED defibrillator cabinet in 3/4 top-down: visible white top rim w/
# red alarm strobe light, clear glass front showing orange-red AED w/ heart-bolt
# =============================================================================
def gen_hs_aed() -> Path:
    c = Canvas(16, 32)
    wht, cw, stl, kaw, kuro = R["white"], R["coolwhite"], R["steel"], R["kawara"], R["kuro"]
    red, org, yel, gls, tel, grn = R["red"], R["orange"], R["yellow"], R["glass"], R["teal"], R["green"]

    # --- 3/4 White Top Roof Rim (x=2..13, y=3..8 -> 5px deep top plane) ---
    c.hline(3, 12, 3, cw[1])                        # material-tinted cool-slate NW edge
    c.vline(2, 4, 27, cw[1])                        # material-tinted left contour
    c.vline(13, 4, 27, kaw[1])                      # shaded 3/4 right contour

    for y in range(4, 8):
        c.set(3, y, wht[6])                         # sunlit left roof bevel
        c.set(12, y, cw[3])                         # shaded right roof cheek
        for x in range(4, 12):
            if y == 4:
                col = cw[5] if x < 10 else cw[4]
            else:
                col = wht[5] if (x + y < 13) else cw[4]
            c.set(x, y, col)

    # Crisp sunlit front roof lip (y=8)
    c.hline(3, 10, 8, wht[6])
    c.hline(11, 12, 8, cw[4])

    # --- Tiny Red Emergency Alarm Strobe Dome on Top (x=6..9, y=1..5) ---
    c.hline(7, 8, 1, red[3])                        # rounded red beacon crown
    c.set(6, 2, red[4]); c.set(7, 2, wht[6])        # bright strobe specular glint
    c.set(8, 2, red[4]); c.set(9, 2, red[2])
    c.set(6, 3, red[4]); c.set(7, 3, org[4])        # warm inner strobe lens glow
    c.set(8, 3, red[3]); c.set(9, 3, red[1])
    c.hline(6, 9, 4, stl[4])                        # chrome beacon mounting ring
    c.set(6, 4, cw[5]); c.set(9, 4, stl[2])
    c.hline(7, 10, 5, cw[3])                        # strobe contact shadow on white roof

    # --- Red Japanese AED Header Fascia (y=9..10) & Side Cheek (x=12) ---
    for y in range(9, 27):
        c.set(12, y, cw[3] if y < 20 else cw[2])    # 3/4 right side depth wall
    c.hline(3, 11, 9, red[4])
    c.set(11, 9, red[3])
    c.hline(3, 11, 10, red[3])
    # Tiny crisp white "AED" + heart indicator pips on red header
    c.set(4, 9, wht[6])
    c.set(6, 9, wht[6]); c.set(8, 9, wht[6]); c.set(10, 9, grn[5])

    # --- Clear Glass Showcase Door (x=3..11, y=11..20) ---
    c.vline(3, 11, 20, wht[6])                      # white door left frame
    c.vline(11, 11, 20, cw[4])                      # white door right frame
    c.hline(3, 11, 20, cw[5])                       # white door bottom rail
    c.rect(4, 11, 10, 19, gls[1])                   # recessed dark glass interior
    c.hline(4, 10, 19, gls[3])                      # lit interior shelf floor

    # Electrode pad cable & pouch tucked on right inside cabinet (x=9..10, y=13..18)
    c.vline(9, 13, 17, cw[4])
    c.set(10, 14, tel[4]); c.set(10, 15, tel[5]); c.set(10, 16, wht[6])

    # Bright Orange-Red AED Defibrillator Unit Inside Glass (x=5..9, y=12..18)
    c.hline(6, 8, 12, stl[5])                       # AED top carry handle
    c.rect(5, 13, 9, 18, org[4])                    # high-visibility orange-red casing
    c.hline(5, 8, 13, org[5])                       # sunlit top casing bevel
    c.vline(5, 13, 17, org[5])
    c.vline(9, 13, 18, red[2])                      # AED unit 3/4 right side shadow
    c.hline(5, 9, 18, red[3])
    # Crisp White Heart + Yellow Lightning Bolt Icon in center (x=6..8, y=14..17)
    c.set(6, 14, wht[6]); c.set(8, 14, wht[6])      # upper heart lobes
    c.set(6, 15, wht[6]); c.set(7, 15, yel[5]); c.set(8, 15, wht[6])  # bolt spark core!
    c.set(7, 16, wht[6])                            # lower heart tip
    c.set(6, 17, grn[5])                            # green READY status LED
    c.set(8, 17, tel[4])                            # shock button pip

    # Diagonal glass specular reflection + chrome pull handle
    c.set(4, 11, gls[6]); c.set(5, 11, wht[6]); c.set(4, 12, gls[6])
    c.set(4, 15, gls[5])
    c.set(11, 15, stl[6]); c.set(11, 16, stl[3])    # chrome door latch

    # --- Lower White/Steel Pedestal Stand & Weighted Base (y=21..29) ---
    for y in range(21, 27):
        c.set(3, y, wht[6] if y < 24 else wht[5])
        for x in range(4, 11):
            c.set(x, y, cw[5] if x < 8 else cw[4])
        c.set(11, y, cw[3])

    # Emergency instruction placard & vertical red medical stripe on pedestal
    c.vline(5, 22, 25, red[4])
    c.rect(7, 22, 9, 24, wht[6])
    c.hline(7, 9, 23, tel[4])

    # Flared Brushed-Steel Floor Base Plate in 3/4 (x=1..14, y=27..29)
    c.hline(2, 13, 27, stl[2])
    c.hline(2, 11, 28, cw[5])                       # sunlit 3/4 steel base top
    c.hline(12, 13, 28, stl[4])
    c.set(1, 28, stl[2]); c.set(14, 28, stl[1])
    c.hline(1, 14, 29, kuro[1])
    c.hline(2, 13, 29, stl[2])

    # Grounded 2-tone contact shadow (y=30..31, x=14..15)
    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(23, 30):
        c.shadow(14, y, core=(y >= 26))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-hs-aed.png")


# =============================================================================
# 2. jp-ogv2-in-hs-drug-drawers.png (32x48, 2x3)
# Pharmacy/hospital glass-top apothecary drug drawer cabinet in 3/4 top-down:
# sunlit cream roof slab, upper glass doors w/ amber/blue bottles, lower grid
# of white labeled pharmacy drawers w/ chrome pulls
# =============================================================================
def gen_hs_drug_drawers() -> Path:
    c = Canvas(32, 48)
    crm, wht, cw, kin = R["cream"], R["white"], R["coolwhite"], R["kinari"]
    gls, blu, tel, grn = R["glass"], R["blue"], R["teal"], R["green"]
    org, fw, yel, pnk, red = R["orange"], R["floorwood"], R["yellow"], R["pink"], R["red"]
    stl, kaw, kuro = R["steel"], R["kawara"], R["kuro"]

    # --- Broad Sunlit Cream 3/4 Roof Slab (x=1..29, y=2..8 -> 6px deep inner roof) ---
    c.hline(2, 28, 2, crm[1])                       # warm material-tinted NW roof edge
    c.vline(1, 3, 43, crm[1])                       # left outer contour
    c.vline(29, 3, 43, kaw[1])                      # shaded 3/4 right outer contour

    for y in range(3, 8):
        c.set(2, y, wht[6])                         # sunlit left roof rim
        c.set(27, y, crm[4])                        # 3/4 right roof cheek
        c.set(28, y, crm[3])
        for x in range(3, 27):
            if y == 3:
                col = wht[6] if x < 20 else crm[6]
            elif y == 7:
                col = crm[6] if x < 22 else crm[5]
            else:
                col = crm[6] if (x + y < 22) else crm[5]
            c.set(x, y, col)

    # Small stainless dispensing tray w/ mortar cup resting on right-top roof (x=20..25, y=3..6)
    c.rect(20, 4, 25, 5, cw[5])
    c.hline(20, 25, 6, crm[3])                      # tray contact shadow on cream roof
    c.set(21, 3, wht[6]); c.set(22, 3, tel[5])      # tiny ceramic mortar/cup
    c.set(24, 4, org[4])                            # amber vial in tray

    # Crisp sunlit front cornice lip (y=8) & overhang shadow (y=9)
    c.hline(2, 24, 8, wht[6])
    c.hline(25, 27, 8, crm[6])
    c.set(28, 8, crm[3])
    c.hline(2, 27, 9, crm[2])
    c.set(28, 9, crm[1])

    # --- Continuous Shaded 3/4 Right Cabinet Side Wall (x=27..28, y=10..43) ---
    for y in range(10, 44):
        c.set(2, y, crm[6] if y < 26 else wht[5])   # sunlit left frame stile
        c.set(27, y, crm[4] if y < 26 else cw[3])
        c.set(28, y, crm[2] if y < 26 else cw[2])

    # --- Upper Double Sliding/Hinged Glass Doors (x=3..26, y=10..24) ---
    # Left glass showcase (x=3..13), center cream mullion (x=14..15), right showcase (x=16..26)
    c.rect(3, 10, 13, 23, gls[1])
    c.rect(16, 10, 26, 23, gls[0])
    c.vline(14, 10, 24, crm[6])                     # sunlit left half of center mullion
    c.vline(15, 10, 24, crm[3])                     # shaded right half of center mullion
    c.hline(3, 26, 24, crm[5])                      # lower glass door rail

    # Two interior glass shelves inside both bays (y=14, y=19)
    c.hline(3, 13, 14, gls[5]); c.hline(16, 26, 14, gls[4])
    c.hline(3, 13, 19, gls[5]); c.hline(16, 26, 19, gls[4])

    # Shelf 1 (y=10..13): Orderly rows of Amber & Cobalt-Blue Medicine Bottles
    # Left bay: 3 amber apothecary bottles + 1 cobalt-blue bottle
    for bx in (4, 7, 10):
        c.set(bx, 10, wht[6])                       # white cap
        c.set(bx, 11, org[5]); c.set(bx + 1, 11, fw[3])
        c.set(bx, 12, wht[6]); c.set(bx + 1, 12, org[3])  # white Rx label
        c.set(bx, 13, org[4]); c.set(bx + 1, 13, fw[2])
    c.set(12, 11, cw[5]); c.set(12, 12, blu[4]); c.set(12, 13, blu[3])

    # Right bay Shelf 1: 3 cobalt-blue reagent bottles + 1 amber jar
    for bx in (17, 20, 23):
        c.set(bx, 10, cw[5])                        # silver/white cap
        c.set(bx, 11, blu[5]); c.set(bx + 1, 11, blu[3])
        c.set(bx, 12, wht[6]); c.set(bx + 1, 12, blu[2])  # Rx label
        c.set(bx, 13, blu[4]); c.set(bx + 1, 13, blu[1])
    c.set(25, 11, wht[6]); c.set(25, 12, org[4]); c.set(25, 13, fw[2])

    # Shelf 2 (y=15..18): Alternating Blue, Amber & Green Tincture Bottles + Ointment Jars
    bottle_specs = [
        (4, blu[5], blu[3], wht[6]),
        (7, org[5], fw[3], crm[6]),
        (10, grn[4], grn[2], wht[6]),
        (17, org[5], fw[2], wht[6]),
        (20, tel[5], tel[3], wht[6]),
        (23, blu[4], blu[2], crm[6]),
    ]
    for bx, hi, sh, lbl in bottle_specs:
        c.set(bx, 15, wht[6])
        c.set(bx, 16, hi); c.set(bx + 1, 16, sh)
        c.set(bx, 17, lbl); c.set(bx + 1, 17, sh)
        c.set(bx, 18, hi); c.set(bx + 1, 18, sh)
    # White clinical ointment canisters at shelf ends
    c.rect(12, 16, 13, 18, wht[6]); c.set(12, 16, tel[4])
    c.rect(25, 16, 26, 18, cw[5]); c.set(25, 16, pnk[4])

    # Shelf 3 (y=20..23): Neat Boxed Pharmaceuticals & Antiseptic Jugs
    c.rect(4, 21, 6, 23, wht[6]); c.hline(4, 6, 21, pnk[4])
    c.rect(8, 20, 10, 23, wht[5]); c.hline(8, 10, 21, tel[4])
    c.rect(11, 21, 13, 23, yel[5]); c.set(12, 22, org[4])
    c.rect(17, 21, 19, 23, cw[5]); c.hline(17, 19, 21, blu[4])
    c.rect(21, 20, 23, 23, wht[6]); c.set(22, 21, red[4])  # red-cross kit box
    c.rect(24, 21, 26, 23, tel[5]); c.vline(26, 21, 23, tel[3])

    # Crisp diagonal glass door reflections & twin chrome handles
    c.set(3, 10, wht[6]); c.set(4, 10, gls[6]); c.set(3, 11, gls[6]); c.set(5, 10, gls[5])
    c.set(16, 10, gls[6]); c.set(17, 10, gls[5]); c.set(16, 11, gls[5])
    c.vline(13, 16, 18, stl[6])                     # left glass door chrome pull
    c.vline(16, 16, 18, stl[5])                     # right glass door chrome pull

    # --- Projecting Mid-Waist Counter Ledge (y=25..26) ---
    c.hline(2, 25, 25, wht[6])
    c.hline(26, 27, 25, crm[5])
    c.hline(2, 27, 26, crm[3])

    # --- Lower Grid of 12 White Labeled Pharmacy Drawers (4 cols x 3 rows, y=27..42) ---
    # Drawer columns: (3..7), (9..13), (15..19), (21..25); stiles at x=8, 14, 20, 26
    for sx in (8, 14, 20, 26):
        c.vline(sx, 27, 42, cw[3] if sx < 20 else cw[2])

    badge_colors = [
        [tel[4], blu[4], pnk[4], grn[4]],
        [org[4], tel[4], yel[4], blu[4]],
        [pnk[4], grn[4], org[4], red[3]],
    ]
    for r_idx, y0 in enumerate((27, 32, 37)):
        c.hline(3, 26, y0, cw[1])                   # recessed horizontal drawer seam
        for c_idx, x0 in enumerate((3, 9, 15, 21)):
            x1 = x0 + 4
            # Sunlit top bevel of white drawer
            top_col = wht[6] if c_idx < 3 else cw[5]
            face_col = wht[5] if (c_idx < 2 and r_idx < 2) else (cw[5] if c_idx < 3 else cw[4])
            c.hline(x0, x1, y0 + 1, top_col)
            for dy in (2, 3, 4):
                c.hline(x0, x1, y0 + dy, face_col if dy < 4 else cw[3])

            # Pharmacy index label holder (row y0+2: color code pip + crisp white card)
            c.set(x0 + 1, y0 + 2, badge_colors[r_idx][c_idx])
            c.set(x0 + 2, y0 + 2, wht[6])
            c.set(x0 + 3, y0 + 2, wht[6])

            # Gleaming chrome pull bar (row y0+3) + dark finger shadow (row y0+4)
            c.set(x0 + 1, y0 + 3, stl[5])
            c.set(x0 + 2, y0 + 3, wht[6])
            c.set(x0 + 3, y0 + 3, stl[4])
            c.hline(x0 + 1, x0 + 3, y0 + 4, stl[2])

    # --- Recessed Clinical Plinth & Grounded 2-Tone Floor Shadow (y=43..47) ---
    c.hline(2, 28, 43, cw[2])
    c.hline(3, 27, 44, kaw[2])
    c.set(2, 44, cw[4]); c.set(28, 44, kaw[1])
    c.hline(1, 29, 45, kuro[1])
    c.hline(2, 27, 45, kaw[1])

    for x in range(2, 31):
        c.shadow(x, 46, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 47, core=False)
    for y in range(34, 46):
        c.shadow(30, y, core=(y >= 39))
        if y >= 41:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-hs-drug-drawers.png")


# =============================================================================
# 3. jp-ogv2-in-hs-overbed-table.png (16x32, 1x2)
# Hospital rolling overbed tray table in 3/4 top-down: broad pale-maple/cream
# tabletop viewed from above (with water cup & tiny clipboard!), chrome C-frame
# support post & low caster wheel base
# =============================================================================
def gen_hs_overbed_table() -> Path:
    c = Canvas(16, 32)
    crm, ced, wood, wht, cw = R["cream"], R["cedar"], R["wood"], R["white"], R["coolwhite"]
    stl, kuro, gls, tel, blu, org, red = (
        R["steel"], R["kuro"], R["glass"], R["teal"], R["blue"], R["orange"], R["red"]
    )

    # --- Grounded Floor Shadow Under Low U-Caster Base (y=26..31) ---
    for x in range(3, 15):
        c.shadow(x, 29, core=(4 <= x <= 13))
        c.shadow(x, 30, core=(4 <= x <= 12))
    for x in range(4, 13):
        c.shadow(x, 31, core=False)
    c.shadow(14, 27, core=False); c.shadow(14, 28, core=True)

    # --- Low Rolling U-Frame Steel Base & 4 Swivel Casters (x=2..13, y=24..29) ---
    # Rear horizontal stabilizer leg (x=3..12, y=24..25)
    c.hline(3, 12, 24, cw[4])
    c.hline(3, 12, 25, stl[3])
    # Right-side connecting C-base spine (x=11..12, y=24..28)
    c.vline(11, 24, 28, cw[5])
    c.vline(12, 24, 28, stl[3])
    # Front horizontal stabilizer leg (x=2..12, y=27..28)
    c.hline(2, 11, 27, wht[6])
    c.hline(2, 12, 28, stl[3])

    # 4 Medical Twin-Wheel Casters (rear-left, rear-right, front-left, front-right)
    for wx, wy in ((2, 25), (12, 25), (2, 28), (11, 28)):
        c.set(wx, wy, stl[5])
        c.set(wx + 1, wy, kuro[2])
        c.set(wx, wy + 1, kuro[1])
        c.set(wx + 1, wy + 1, kuro[0])

    # --- Offset Telescopic Chrome Support Post on Right (x=10..12, y=14..26) ---
    # Leaves open cantilever under-clearance on left (x=2..9, y=15..23) to slide over a bed!
    for y in range(14, 25):
        c.set(10, y, stl[2] if y < 19 else stl[3])
        c.set(11, y, wht[6] if y < 19 else cw[5])   # gleaming chrome column highlight
        c.set(12, y, kuro[2] if y >= 19 else stl[3])
    # Black/amber height-release locking lever at mid-column (x=8..10, y=18..19)
    c.set(9, 18, kuro[1]); c.set(8, 19, org[4]); c.set(9, 19, kuro[1])
    # Under-tray steel cantilever bracket (x=5..12, y=14..15)
    c.hline(5, 12, 14, stl[2])
    c.hline(8, 12, 15, kuro[2])

    # --- BROAD 3/4 PALE-MAPLE / CREAM TABLETOP (x=1..14, y=3..13 -> 11px tall!) ---
    # Molded anti-spill wood-grain rim around broad cream laminate tray surface
    c.hline(2, 13, 3, wood[3])                      # warm material-tinted NW edge
    c.vline(1, 4, 12, wood[3])                      # left rim contour
    c.vline(14, 4, 12, wood[2])                     # shaded right 3/4 rim contour

    for y in range(4, 12):
        for x in range(2, 14):
            if y == 4:
                col = ced[6] if x < 11 else ced[5]  # raised rear spill lip
            elif x == 2:
                col = ced[6]                        # sunlit left spill lip
            elif x == 13:
                col = ced[4]                        # shaded right spill lip
            elif y == 11:
                col = wht[6] if x < 10 else crm[6]  # crisp sunlit front lip highlight
            else:
                # Broad horizontal cream/maple laminate tray surface
                col = crm[6] if (x + y < 16) else crm[5]
            c.set(x, y, col)

    # 2px Front & Right 3/4 Slab Thickness (y=12..13)
    c.hline(2, 11, 12, ced[5])
    c.hline(12, 13, 12, ced[4])
    c.hline(2, 13, 13, wood[3])
    c.set(1, 12, wood[3]); c.set(14, 12, wood[2])

    # Prop A on Tabletop: Tiny Medical Clipboard / Diet Card on Left (x=3..7, y=5..10)
    c.rect(3, 6, 6, 9, ced[3])                      # warm hardboard backing
    c.hline(4, 5, 5, stl[6])                        # silver spring clip at top
    c.rect(4, 6, 6, 9, wht[6])                      # crisp white patient chart sheet
    c.hline(4, 5, 7, tel[4])                        # aqua chart header line
    c.set(4, 8, red[3]); c.set(5, 8, cw[3])         # vitals/meal note ticks
    c.vline(7, 7, 10, crm[3])                       # clipboard contact shadow on tabletop
    c.hline(4, 7, 10, crm[4])

    # Prop B on Tabletop: Hospital Water Cup w/ Lid & Straw on Right (x=9..11, y=4..9)
    c.set(10, 4, pnk_or_tel := red[4])              # bendy straw tip peeking out!
    c.hline(9, 11, 5, wht[6])                       # white spill-proof cup lid
    c.set(9, 6, gls[6]); c.set(10, 6, gls[5]); c.set(11, 6, gls[3])
    c.set(9, 7, gls[5]); c.set(10, 7, tel[4]); c.set(11, 7, tel[3])  # clear water level
    c.set(9, 8, gls[4]); c.set(10, 8, tel[3]); c.set(11, 8, tel[2])
    c.hline(10, 12, 9, crm[3])                      # cup contact shadow on tabletop

    return c.save("jp-ogv2-in-hs-overbed-table.png")


# =============================================================================
# 4. jp-ogv2-in-hs-patient-locker.png (16x32, 1x2)
# Hospital bedside wooden-cream patient cabinet/locker (shotodai) in 3/4 top-down:
# visible wood-trim top ledge holding tissue box & tiny cup, upper drawer +
# lower locker door w/ clean handle
# =============================================================================
def gen_hs_patient_locker() -> Path:
    c = Canvas(16, 32)
    crm, ced, wood, dw = R["cream"], R["cedar"], R["wood"], R["darkwood"]
    wht, cw, stl, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    tel, gls, blu, grn = R["teal"], R["glass"], R["blue"], R["green"]

    # --- Visible Warm Wood-Trim 3/4 Top Ledge (x=1..13, y=3..9 -> 6px deep top) ---
    c.hline(2, 12, 3, wood[2])                      # raised wood gallery back rail edge
    c.vline(1, 4, 28, wood[2])                      # left warm wood contour
    c.vline(13, 4, 28, dw[1])                       # shaded right 3/4 wood contour

    for y in range(4, 9):
        c.set(2, y, ced[6])                         # sunlit left cedar gallery rim
        c.set(11, y, ced[5] if y < 8 else ced[6])
        c.set(12, y, ced[3])                        # 3/4 right side top bevel
        for x in range(3, 11):
            if y == 4:
                col = ced[5]                        # warm cedar rear raised lip
            elif y == 8:
                col = wht[6] if x < 9 else crm[6]   # sunlit front bullnose highlight
            else:
                col = crm[6] if (x + y < 13) else crm[5]
            c.set(x, y, col)

    c.hline(2, 11, 9, ced[5])                       # warm wood front bullnose trim
    c.set(12, 9, wood[4])

    # Prop A on Top Ledge: Pastel-Blue Tissue Box w/ Popped White Tissue (x=3..7, y=2..7)
    c.set(5, 2, wht[6])                             # crisp white tissue peak!
    c.set(4, 3, wht[6]); c.set(5, 3, wht[6]); c.set(6, 3, cw[5])
    c.hline(3, 7, 4, gls[6])                        # sunlit pastel-aqua tissue box top
    c.set(5, 4, wht[6])                             # tissue slot collar
    c.hline(3, 6, 5, blu[5]); c.set(7, 5, blu[3])   # box front & 3/4 side
    c.hline(3, 6, 6, blu[4]); c.set(7, 6, blu[2])
    c.hline(4, 8, 7, crm[3])                        # tissue box shadow on top deck

    # Prop B on Top Ledge: Tiny Ceramic Tea/Water Cup on Right (x=9..10, y=5..7)
    c.set(9, 5, wht[6]); c.set(10, 5, cw[5])        # ceramic cup rim
    c.set(9, 6, grn[5]); c.set(10, 6, grn[3])       # celadon-green yunomi body
    c.set(9, 7, grn[4]); c.set(10, 7, grn[2])
    c.set(11, 7, crm[3])                            # cup contact shadow

    # --- Shaded 3/4 Right Wooden Side Panel & Left Cedar Stile (y=10..27) ---
    for y in range(10, 28):
        c.set(2, y, ced[6] if y < 18 else ced[5])   # warm sunlit left wood stile
        c.set(11, y, ced[4] if y < 18 else wood[5]) # front-right wood stile
        c.set(12, y, wood[4] if y < 19 else wood[3])  # 3/4 right wooden side wall!

    # --- Slim Pull-Out Meal/Towel Slide Board (y=10..11) ---
    c.hline(3, 10, 10, wood[3])
    c.hline(3, 10, 11, ced[6])
    c.hline(5, 8, 11, wht[6])                       # recessed slide-board grip lip

    # --- Upper Cream Bedside Drawer (x=3..10, y=12..16) ---
    c.hline(3, 10, 12, wood[3])                     # top drawer seam
    c.hline(3, 9, 13, wht[6]); c.set(10, 13, crm[6])
    c.hline(3, 9, 14, crm[6]); c.set(10, 14, crm[5])
    c.hline(3, 9, 15, crm[5]); c.set(10, 15, crm[4])
    c.hline(3, 10, 16, crm[3])
    # Clean silver drawer handle (x=5..8, y=14)
    c.set(5, 14, stl[5]); c.set(6, 14, wht[6]); c.set(7, 14, wht[6]); c.set(8, 14, stl[4])
    c.hline(6, 7, 15, crm[3])

    # --- Lower Cream Locker Door w/ Clean Vertical Handle (x=3..10, y=17..27) ---
    c.hline(3, 10, 17, wood[3])                     # door top seam
    for y in range(18, 27):
        for x in range(3, 11):
            if y == 18:
                col = wht[6] if x < 9 else crm[6]
            elif y == 26:
                col = crm[3]
            elif x == 3:
                col = crm[6]
            elif x == 10:
                col = crm[4]
            else:
                col = crm[5] if (x + y < 29) else crm[4]
            c.set(x, y, col)

    # Small patient number plate (x=4..5, y=19) + vertical brushed-chrome handle (x=9, y=20..23)
    c.set(4, 19, tel[4]); c.set(5, 19, wht[6])
    c.set(9, 20, wht[6])
    c.set(9, 21, cw[5])
    c.set(9, 22, stl[5])
    c.set(9, 23, stl[3])
    c.vline(8, 21, 23, crm[3])                      # recessed finger pocket beside handle
    c.hline(2, 11, 27, ced[4])                      # bottom wood rail

    # --- Warm Wood Plinth Base & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, wood[2])
    c.set(2, 28, wood[4]); c.set(11, 28, wood[3])
    c.hline(1, 13, 29, dw[1])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-hs-patient-locker.png")


# =============================================================================
# 5. jp-ogv2-in-hs-sharps-bin.png (16x16, 1x1)
# Bright yellow hospital biohazard sharps disposal bin in 3/4 top-down:
# molded red/white hinged top funnel lid seen from above, tapered warm-yellow
# plastic bin body w/ dark biohazard emblem & floor shadow
# =============================================================================
def gen_hs_sharps_bin() -> Path:
    c = Canvas(16, 16)
    yel, org, red, maple = R["yellow"], R["orange"], R["red"], R["maple"]
    wht, cw, crm = R["white"], R["coolwhite"], R["cream"]

    # --- Molded White & Red Hinged 3/4 Top Funnel Lid (x=3..12, y=1..6 -> 5px top!) ---
    c.hline(4, 11, 1, red[2])                       # material-tinted crimson rear lid edge
    c.set(3, 2, cw[2]); c.set(12, 2, red[1])

    # White translucent outer lid deck + bright red safety funnel flap in center
    c.set(3, 3, cw[2]); c.set(4, 2, wht[6]); c.set(11, 2, cw[4]); c.set(12, 3, cw[2])
    c.hline(5, 10, 2, red[4])                       # red hinged flap rear arch
    c.set(5, 2, red[5]); c.set(6, 2, red[5])

    # Row y=3..4: 3/4 funnel lid plane with dark crimson needle drop slot!
    c.set(4, 3, wht[6]); c.set(5, 3, red[5]); c.set(6, 3, red[4])
    c.set(7, 3, maple[0]); c.set(8, 3, maple[0])    # dark needle disposal aperture (ZERO #000000)
    c.set(9, 3, red[3]); c.set(10, 3, red[3]); c.set(11, 3, cw[4])

    c.set(3, 4, cw[2]); c.set(4, 4, wht[6])
    c.set(5, 4, red[4]); c.set(6, 4, wht[6]); c.set(7, 4, wht[6])  # translucent flap catchlight
    c.set(8, 4, red[4]); c.set(9, 4, red[3]); c.set(10, 4, cw[5])
    c.set(11, 4, cw[4]); c.set(12, 4, cw[2])

    # Row y=5..6: Overhanging white snap-lock lid collar lip
    c.set(3, 5, wht[6])
    c.hline(4, 9, 5, wht[6])
    c.hline(10, 11, 5, cw[4])
    c.set(12, 5, cw[2])
    c.hline(3, 9, 6, cw[5])
    c.hline(10, 12, 6, cw[3])

    # --- Tapered Bright Warm-Yellow Plastic Bin Body (y=7..13) ---
    # Upper body rows y=7..9 (width x=3..12), tapering 1px inward at y=10..13 (x=4..11)
    for y in range(7, 14):
        x0 = 3 if y <= 9 else 4
        x1 = 12 if y <= 9 else 11
        for x in range(x0, x1 + 1):
            if y == 7:
                # Crisp lid overhang shadow on yellow plastic
                col = yel[2] if x < 10 else yel[1]
            elif y == 13:
                col = yel[1] if x > 4 else yel[2]
            elif x == x0:
                col = yel[2] if y >= 11 else yel[3]  # warm amber-tinted left contour
            elif x == x1:
                col = yel[0]                        # warm dark-amber right contour
            elif x == x0 + 1:
                col = crm[6] if y == 8 else yel[5]  # sunlit bright yellow left highlight
            elif x >= x1 - 1:
                col = org[3] if y >= 10 else yel[3]  # 3/4 shaded warm amber right side
            else:
                col = yel[4] if (x + y < 18) else yel[3]
            c.set(x, y, col)

    # Red maximum fill-line indicator dash on upper front (y=8)
    c.set(5, 8, red[4]); c.set(9, 8, red[3])

    # Crisp Dark Biohazard Trefoil Emblem on Front (x=6..9, y=9..12, ZERO #000000)
    c.set(7, 9, maple[1]); c.set(8, 9, red[2])      # top biohazard ring lobe
    c.set(7, 10, yel[5]); c.set(8, 10, org[4])      # bright yellow trefoil center hole
    c.set(6, 10, maple[1]); c.set(9, 10, maple[1])  # outer crescent tips
    c.set(6, 11, maple[0]); c.set(7, 11, maple[1])  # bottom-left biohazard lobe
    c.set(8, 11, maple[0]); c.set(9, 11, red[2])    # bottom-right biohazard lobe
    c.hline(6, 8, 12, red[3])                       # tiny red "BIOHAZARD" caution bar

    # --- Grounded 2-Tone Contact Shadow (y=12..15) ---
    for x in range(4, 14):
        c.shadow(x, 14, core=(5 <= x <= 12))
    for x in range(5, 13):
        c.shadow(x, 15, core=False)
    c.shadow(12, 11, core=False)
    c.shadow(12, 12, core=True); c.shadow(13, 12, core=False)
    c.shadow(12, 13, core=True); c.shadow(13, 13, core=True)

    return c.save("jp-ogv2-in-hs-sharps-bin.png")


# =============================================================================
# 6. jp-ogv2-in-hs-stretcher.png (32x32, 2x2)
# Modern hospital rolling patient transport stretcher (gurney) in 3/4 top-down:
# broad sky-blue padded mattress & crisp white pillow viewed from above,
# folding chrome side guard rails, lower steel frame w/ IV pole nub & casters
# =============================================================================
def gen_hs_stretcher() -> Path:
    c = Canvas(32, 32)
    gls, blu, til, tel, nav = R["glass"], R["blue"], R["tile"], R["teal"], R["navy"]
    wht, cw, stl, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    grn, red, org = R["green"], R["red"], R["orange"]

    # --- Grounded 2-Tone Floor Shadow Beneath Rolling Chassis (x=3..30, y=25..30) ---
    for y in range(26, 30):
        for x in range(4, 30):
            c.shadow(x, y, core=(6 <= x <= 27 and 26 <= y <= 28))
    c.shadow(3, 27, core=False); c.shadow(30, 27, core=False); c.shadow(30, 28, core=False)

    # --- Rear Casters Peeking Behind Undercarriage (y=23..25) ---
    c.rect(7, 23, 8, 25, kuro[2]); c.set(7, 25, kuro[0])
    c.rect(23, 23, 24, 25, kuro[2]); c.set(24, 25, kuro[0])

    # --- Rear Folding Chrome Side Guard Rail & Telescoping IV Pole Nub (y=1..6) ---
    # Stainless IV pole nub at rear-left head corner (x=4..5, y=1..6)
    c.set(3, 1, cw[5]); c.set(6, 1, stl[5])         # twin curved IV bag hooks!
    c.hline(4, 5, 1, wht[6])
    c.vline(4, 2, 6, wht[6])
    c.vline(5, 2, 6, stl[4])
    c.set(4, 4, tel[4])                             # blue height lock collar on IV pole

    # Far (north) chrome guard rail peeking behind mattress (x=8..24, y=4..6)
    c.hline(9, 23, 4, cw[5])
    c.hline(8, 24, 5, stl[3])
    for rx in (8, 13, 18, 24):
        c.set(rx, 6, stl[3])

    # --- Ergonomic Push Handles at Head (left x=1..2) & Foot (right x=29..30) ---
    c.vline(1, 9, 15, stl[4]); c.set(2, 9, cw[5]); c.set(2, 15, stl[3])
    c.vline(30, 9, 15, stl[3]); c.set(29, 9, cw[4]); c.set(29, 15, stl[2])

    # --- BROAD 3/4 SKY-BLUE PADDED MATTRESS & WHITE PILLOW (x=2..29, y=6..18 -> 13px!) ---
    for y in range(6, 19):
        x0 = 3 if y in (6, 18) else 2
        x1 = 28 if y in (6, 18) else 29
        for x in range(x0, x1 + 1):
            if y == 6:
                c.set(x, y, til[2] if 5 <= x <= 26 else stl[3])
            elif y == 18:
                # Molded white/silver perimeter bumper frame under mattress
                c.set(x, y, tel[3] if x in (3, 4, 27, 28) else cw[4])
            elif x in (x0, x1):
                # Corner protective teal bumpers + frame edge
                c.set(x, y, tel[4] if y in (7, 8, 16, 17) else stl[3])
            elif y == 17:
                # 3/4 vertical front thickness of sky-blue vinyl mattress
                c.set(x, y, blu[3] if x < 24 else blu[2])
            elif y == 16:
                # Crisp sunlit front-top bevel fold of sky-blue mattress!
                c.set(x, y, gls[6] if x < 23 else gls[5])
            elif y == 7:
                c.set(x, y, gls[5] if x < 22 else blu[5])
            else:
                # Broad horizontal sky-blue padded top w/ 3-panel articulation seams
                if x in (11, 20):
                    c.set(x, y, til[3] if y < 15 else blu[3])
                else:
                    q = (x + y) % 6
                    c.set(x, y, gls[5] if (q == 0 and x < 22) else (blu[5] if x < 23 else blu[4]))

    # Plump Crisp White Pillow on Head Section (x=4..9, y=8..15)
    for y in range(8, 16):
        px0 = 5 if y in (8, 15) else 4
        px1 = 8 if y in (8, 15) else 9
        for x in range(px0, px1 + 1):
            if y == 8 or x == px0:
                c.set(x, y, cw[3])
            elif y == 15 or x == px1:
                c.set(x, y, cw[4])
            elif x <= 7 and y <= 12:
                c.set(x, y, wht[6])                 # bright sunlit pillow crown
            else:
                c.set(x, y, wht[5])
    c.set(6, 12, cw[4])                             # soft head-cradle dimple

    # Patient Safety Restraint Strap & Metal Buckle Across Midsection (x=15..16, y=7..17)
    for y in range(7, 18):
        c.set(15, y, nav[2] if y < 16 else nav[1])
        c.set(16, y, nav[1] if y < 16 else nav[0])
    c.set(15, 11, wht[6]); c.set(16, 11, stl[5])    # quick-release silver buckle!
    c.set(15, 12, org[4])                           # orange buckle release tab

    # --- Foreground Folding Chrome Side Guard Rail (x=7..24, y=14..19) ---
    # Open tubular bar so the broad sky-blue mattress remains brightly visible!
    c.hline(8, 23, 14, wht[6])                      # gleaming top chrome rail
    c.set(7, 15, wht[6]); c.set(24, 15, stl[4])
    for rx in (7, 12, 18, 24):
        c.vline(rx, 15, 19, cw[5] if rx < 18 else stl[4])
    c.hline(7, 24, 19, stl[4])

    # --- Lower Hydraulic Steel Frame, O2 Cylinder Tray & Swivel Casters (y=19..27) ---
    # Scissor/hydraulic lift struts (y=19..22)
    c.vline(9, 19, 22, stl[4]); c.vline(10, 19, 22, kuro[2])
    c.vline(21, 19, 22, stl[4]); c.vline(22, 19, 22, kuro[2])

    # Lower steel undercarriage tray (x=4..27, y=22..24)
    c.hline(4, 27, 22, cw[4])
    c.hline(4, 27, 23, stl[3])
    c.hline(5, 26, 24, kuro[2])

    # Green portable medical oxygen tank resting in lower stretcher tray (x=11..17, y=21..22)
    c.hline(11, 15, 21, grn[5])
    c.hline(11, 15, 22, grn[3])
    c.set(16, 21, wht[6]); c.set(17, 21, stl[5])    # white shoulder & brass/silver regulator!

    # Central red/green steer-brake foot pedal (x=19..20, y=24)
    c.set(19, 24, red[4]); c.set(20, 24, grn[4])

    # Front-left (x=4..6) & Front-right (x=25..27) Swivel Medical Casters (y=24..27)
    for wx in (4, 25):
        c.hline(wx, wx + 1, 24, wht[6])             # white caster fork shroud
        c.rect(wx, 25, wx + 2, 27, kuro[2])
        c.set(wx + 1, 26, cw[5])                    # wheel hub cap
        c.set(wx, 27, kuro[1]); c.set(wx + 2, 27, kuro[0])

    return c.save("jp-ogv2-in-hs-stretcher.png")


# =============================================================================
# 7. jp-ogv2-in-hs-toy-shelf.png (32x32, 2x2)
# Pediatric waiting-room low wooden toy & picture-book shelf in 3/4 top-down:
# wide warm-birch top ledge w/ colorful wooden blocks & cute plush bear,
# 2 open cubby tiers packed w/ colorful picture books & pastel toy bins
# =============================================================================
def gen_hs_toy_shelf() -> Path:
    c = Canvas(32, 32)
    crm, ced, wood, cha, dw = R["cream"], R["cedar"], R["wood"], R["cha"], R["darkwood"]
    wht, cw = R["white"], R["coolwhite"]
    red, org, yel, grn, blu, tel, pnk = (
        R["red"], R["orange"], R["yellow"], R["green"], R["blue"], R["teal"], R["pink"]
    )
    gls = R["glass"]

    # --- Broad Warm-Birch 3/4 Top Ledge (x=1..29, y=6..12 -> 6px inner top!) ---
    c.hline(2, 28, 6, wood[3])                      # soft warm wood NW edge
    c.vline(1, 7, 27, wood[3])                      # left child-safe rounded wood edge
    c.vline(29, 7, 27, dw[2])                       # shaded 3/4 right wood edge

    for y in range(7, 12):
        c.set(2, y, crm[6])                         # sunlit left birch rim
        c.set(27, y, ced[5])                        # 3/4 right birch cheek
        c.set(28, y, ced[4])
        for x in range(3, 27):
            if y == 7:
                col = crm[6] if x < 20 else crm[5]
            elif y == 11:
                col = wht[6] if x < 21 else crm[6]  # sunlit child-safe rounded front lip!
            else:
                col = crm[6] if (x + y < 24) else ced[6]
            c.set(x, y, col)

    c.hline(2, 26, 12, ced[5])                      # warm birch front thickness
    c.hline(27, 28, 12, ced[4])

    # --- Prop 1 on Top Ledge: Colorful Wooden Toy Blocks on Left (x=4..14, y=3..10) ---
    # Red 3/4 cube block (x=4..6, y=6..9) + Yellow pitched roof triangle on top (x=4..6, y=4..5)
    c.set(5, 4, yel[5])
    c.hline(4, 6, 5, yel[4]); c.set(4, 5, yel[5])
    c.hline(4, 6, 6, red[5])                        # red cube 3/4 top
    c.rect(4, 7, 5, 9, red[4]); c.vline(6, 7, 9, red[2])

    # Sky-blue 3/4 arch block (x=7..10, y=6..9)
    c.hline(7, 10, 6, gls[6])                       # blue block 3/4 top
    c.rect(7, 7, 9, 9, blu[4]); c.vline(10, 7, 9, blu[2])
    c.set(8, 9, crm[5])                             # tiny bridge arch cutout!

    # Mint-green cylinder/cube block slightly forward (x=11..13, y=7..10)
    c.hline(11, 13, 7, grn[5])
    c.rect(11, 8, 12, 10, grn[4]); c.vline(13, 8, 10, grn[2])
    c.hline(5, 14, 10, ced[4]); c.set(14, 9, ced[4])  # blocks contact shadow on birch top

    # --- Prop 2 on Top Ledge: Cute Plush Teddy Bear on Right (x=18..25, y=1..10) ---
    # Round bear ears (x=19..20 & x=23..24, y=1..2)
    c.set(19, 1, cha[5]); c.set(20, 1, cha[4])
    c.set(19, 2, cha[6]); c.set(20, 2, pnk[4])      # pink inner ear!
    c.set(23, 1, cha[5]); c.set(24, 1, cha[3])
    c.set(23, 2, pnk[4]); c.set(24, 2, cha[4])

    # Plush honey-brown bear head (x=19..24, y=2..5)
    c.hline(20, 23, 2, cha[6])
    c.hline(19, 24, 3, cha[5]); c.set(19, 3, cha[6]); c.set(24, 3, cha[3])
    c.hline(19, 24, 4, cha[5]); c.set(24, 4, cha[3])
    # Cute dark-plum button eyes (ZERO #000000) + cream snout muzzle
    c.set(20, 3, cha[1]); c.set(23, 3, cha[1])
    c.set(21, 4, crm[6]); c.set(22, 4, crm[6])      # cream muzzle
    c.set(21, 3, cha[5]); c.set(22, 4, cha[1])      # tiny button nose pip
    c.hline(20, 23, 5, pnk[4]); c.set(21, 5, red[4]); c.set(22, 5, red[4])  # cute red/pink bowtie!

    # Chubby sitting tummy, cream belly patch & outstretched stubby paws (x=18..25, y=6..9)
    c.set(18, 6, cha[5]); c.set(25, 6, cha[3])      # stubby arms
    c.set(18, 7, cha[4]); c.set(25, 7, cha[2])
    c.rect(19, 6, 24, 8, cha[5])
    c.rect(20, 6, 23, 8, crm[6])                    # soft cream tummy patch
    c.vline(24, 6, 8, cha[3])
    # Sitting plush feet pads forward at y=8..9
    c.set(19, 8, cha[6]); c.set(19, 9, crm[5]); c.set(20, 9, cha[4])
    c.set(23, 9, cha[4]); c.set(24, 8, cha[5]); c.set(24, 9, crm[5])
    c.hline(20, 25, 10, ced[4]); c.set(26, 9, ced[4])  # bear contact shadow on birch top

    # --- Warm Birch Cabinet Frame, 3/4 Right Side & 2 Open Cubby Tiers (y=13..28) ---
    for y in range(13, 28):
        c.set(2, y, crm[6] if y < 21 else ced[6])   # sunlit left frame
        c.set(26, y, ced[5])                        # front-right stile
        c.set(27, y, ced[4])                        # 3/4 right side wall
        c.set(28, y, wood[4])

    # Center vertical birch divider (x=14) & horizontal mid-shelf (y=20) -> 2x2 Open Cubbies!
    c.vline(14, 13, 26, ced[6])
    c.hline(3, 25, 20, crm[6])
    c.hline(3, 25, 27, ced[6])                      # bottom cubby floor ledge

    # --- UPPER 2 CUBBIES (y=13..19): Packed w/ Upright Colorful Picture Books! ---
    c.rect(3, 13, 13, 19, wood[2])                  # warm recessed cubby shadow
    c.rect(15, 13, 25, 19, wood[2])
    c.hline(3, 13, 19, ced[4]); c.hline(15, 25, 19, ced[4])

    # Left-Upper Cubby Picture Books (x=3..13, varied heights y=14..19 w/ white page tops!)
    books_left = [
        (3, 14, red[4], red[5]),
        (4, 14, red[3], wht[6]),
        (5, 15, yel[4], yel[5]),
        (6, 14, blu[4], wht[6]),
        (7, 14, blu[3], gls[6]),
        (8, 15, grn[4], grn[5]),
        (9, 14, pnk[4], pnk[5]),
        (10, 15, org[4], wht[6]),
        (11, 15, tel[4], tel[5]),
    ]
    for bx, by0, bcol, topc in books_left:
        c.set(bx, by0, topc)                        # 3/4 top book page/cover edge!
        c.vline(bx, by0 + 1, 19, bcol)
        if (bx % 2 == 1):
            c.set(bx, by0 + 2, wht[6])              # cute spine title sticker

    # Leaning picture book at x=12..13
    c.set(12, 15, yel[5]); c.set(12, 16, yel[4]); c.set(13, 17, yel[4])
    c.set(13, 18, yel[3]); c.set(13, 19, yel[3])

    # Right-Upper Cubby: Tall Picture Books (x=15..20) + Displayed Front-Facing Storybook (x=21..25)!
    for bx, by0, bcol, topc in [
        (15, 14, tel[4], wht[6]),
        (16, 15, pnk[4], pnk[5]),
        (17, 14, yel[4], yel[5]),
        (18, 14, grn[4], wht[6]),
        (19, 15, blu[4], blu[5]),
    ]:
        c.set(bx, by0, topc)
        c.vline(bx, by0 + 1, 19, bcol)
        c.set(bx, 17, crm[6])
    # Face-out illustrated storybook cover (x=21..24, y=14..19)
    c.rect(21, 14, 24, 19, wht[6])
    c.hline(21, 24, 14, org[4])
    c.rect(22, 16, 23, 17, yel[4])                  # sunny illustration on cover
    c.hline(21, 24, 18, grn[4])

    # --- LOWER 2 CUBBIES (y=21..26): Pastel Pull-Out Toy Bins Overflowing w/ Toys! ---
    c.rect(3, 21, 13, 26, wood[2])
    c.rect(15, 21, 25, 26, wood[2])

    # Bin 1 (Left-Lower x=4..12, y=22..26): Pastel Pink Toy Bin w/ yellow & blue toys peeking!
    c.set(5, 21, yel[5]); c.set(6, 21, yel[4])      # yellow toy peeking out of bin
    c.set(9, 21, gls[6]); c.set(10, 21, blu[4])     # sky-blue ball peeking out
    c.hline(4, 12, 22, pnk[5])                      # pastel pink bin 3/4 rim
    c.set(7, 22, wood[2]); c.set(8, 22, wood[2])    # curved scoop grip cutout!
    c.rect(4, 23, 11, 26, pnk[4])
    c.vline(4, 23, 26, pnk[5])
    c.vline(12, 23, 26, pnk[3])                     # bin 3/4 right cheek
    c.set(8, 24, wht[6])                            # cute star/heart label on pink bin

    # Bin 2 (Right-Lower x=16..24, y=22..26): Pastel Mint-Aqua Toy Bin w/ coral & yellow toys!
    c.set(18, 21, org[5]); c.set(19, 21, red[4])    # coral ring toy peeking out
    c.set(21, 21, yel[5]); c.set(22, 21, grn[5])
    c.hline(16, 24, 22, tel[5])                     # pastel mint-aqua bin 3/4 rim
    c.set(19, 22, wood[2]); c.set(20, 22, wood[2])  # curved scoop grip cutout!
    c.rect(16, 23, 23, 26, tel[4])
    c.vline(16, 23, 26, tel[5])
    c.vline(24, 23, 26, tel[3])
    c.set(20, 24, wht[6])                           # cute label pip on aqua bin

    # --- Low Child-Safe Birch Plinth & Soft Floor Shadow (y=28..31) ---
    c.hline(2, 28, 28, wood[4])
    c.set(2, 28, ced[5]); c.set(28, 28, wood[3])
    c.hline(1, 29, 29, dw[2])

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(21, 30):
        c.shadow(30, y, core=(y >= 25))
        if y >= 27:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-hs-toy-shelf.png")


# =============================================================================
# 8. jp-ogv2-in-hp-stretcher.png (32x16, 2x1)
# Weathered/abandoned-ward horizontal rolling stretcher in 3/4 top-down (32x16):
# clearly visible tilted grey-stained canvas/vinyl mattress top viewed from above,
# rusted chrome rails, wheeled tubular frame & shadow
# =============================================================================
def gen_hp_stretcher() -> Path:
    c = Canvas(32, 16)
    con, ibu, pav, stl, kuro = R["concrete"], R["ibushi"], R["pavement"], R["steel"], R["kuro"]
    kin, strw, cha, aka, soil = R["kinari"], R["straw"], R["cha"], R["aka"], R["soil"]

    # --- Grounded Floor Shadow Along Compact 32x16 Base (y=13..15) ---
    for x in range(3, 30):
        c.shadow(x, 14, core=(5 <= x <= 27))
    for x in range(5, 29):
        c.shadow(x, 15, core=False)
    c.shadow(30, 14, core=False)

    # --- Rear Rusted-Chrome Side Rail Peeking Along Top (x=7..24, y=0..2) ---
    c.hline(8, 23, 0, ibu[4])
    c.set(11, 0, cha[4]); c.set(18, 0, aka[3])      # rust oxidation patches on top rail
    for rx in (8, 14, 19, 23):
        c.set(rx, 1, stl[3] if rx != 19 else cha[3])

    # Tarnished tubular push handles at head (left x=1..2) & foot (right x=29..30)
    c.vline(1, 3, 8, stl[3]); c.set(1, 5, cha[3]); c.set(2, 3, ibu[5]); c.set(2, 8, cha[2])
    c.vline(30, 4, 8, stl[2]); c.set(29, 4, ibu[4]); c.set(30, 6, cha[2])

    # --- BROAD 3/4 WEATHERED GREY-STAINED CANVAS MATTRESS TOP (x=2..29, y=1..9 -> 8px!) ---
    for y in range(1, 10):
        x0 = 3 if y in (1, 9) else 2
        x1 = 28 if y in (1, 9) else 29
        for x in range(x0, x1 + 1):
            if y == 1:
                c.set(x, y, pav[2] if x < 22 else ibu[2])
            elif y == 9:
                # 3/4 vertical front edge of worn canvas mattress + rusted frame rim
                c.set(x, y, cha[3] if x in (6, 17, 25) else ibu[2])
            elif x in (x0, x1):
                c.set(x, y, pav[2] if x == x0 else kuro[2])
            elif y == 8:
                # Front-top worn vinyl bevel ridge
                c.set(x, y, con[5] if x < 20 else ibu[5])
            elif y == 2:
                c.set(x, y, ibu[6] if x < 18 else con[4])
            else:
                # Broad dusty grey-beige canvas top surface viewed from above
                c.set(x, y, con[5] if (x + y) % 5 != 0 else pav[4])

    # Realistic Weathered Stains, Creased Pillow & Foam Tear on Broad Mattress Top:
    # 1) Deflated dusty kinari/grey pillow on left head end (x=4..8, y=2..7)
    c.rect(4, 3, 8, 6, kin[4])
    c.hline(4, 7, 3, con[6])                        # dusty pale highlight
    c.set(6, 5, pav[3]); c.set(7, 5, strw[2])       # yellowed stain in pillow crease
    c.hline(4, 8, 7, pav[3])

    # 2) Water-ring & rust-brown stains on center canvas (x=12..16, y=4..6)
    c.set(13, 4, strw[3]); c.set(14, 4, strw[2]); c.set(15, 5, strw[3])
    c.set(13, 5, aka[3]); c.set(14, 5, cha[3])      # dried dark rust/medicine stain
    c.set(12, 6, pav[3]); c.set(15, 6, soil[3])

    # 3) Small ripped vinyl gash exposing aged yellow foam on right (x=21..23, y=4..5)
    c.set(21, 4, pav[1]); c.set(22, 4, strw[4]); c.set(23, 4, strw[3])
    c.set(22, 5, pav[2])

    # Hanging frayed restraint strap end at x=17, y=6..10
    c.vline(17, 6, 10, kuro[2]); c.set(17, 8, stl[4])

    # --- Foreground Slightly Bent Rusted-Chrome Guard Rail (x=7..24, y=7..10) ---
    for x in range(8, 24):
        ry = 7 if x < 18 else 8                     # slightly sagging bent rail on right!
        rcol = ibu[6] if x in (9, 10, 15) else (cha[4] if x in (12, 13, 20, 21) else stl[4])
        c.set(x, ry, rcol)
    for rx in (8, 14, 23):
        c.vline(rx, 8, 10, stl[3] if rx != 14 else cha[3])

    # --- Wheeled Rusted Tubular Undercarriage & 4 Caster Wheels (y=10..14) ---
    c.hline(4, 27, 10, stl[3])
    c.set(10, 10, cha[3]); c.set(21, 10, cha[2]); c.set(25, 10, aka[2])
    c.hline(5, 26, 11, kuro[2])
    # Cross-brace struts
    c.set(8, 11, stl[3]); c.set(9, 12, cha[2])
    c.set(23, 11, stl[3]); c.set(22, 12, cha[2])
    c.hline(7, 24, 12, stl[2])

    # Rear casters peeking (x=9..10 & x=21..22, y=12..13)
    c.rect(9, 12, 10, 13, kuro[1])
    c.rect(21, 12, 22, 13, kuro[1])

    # Front tarnished caster wheels (x=4..5 & x=26..27, y=11..14)
    for wx in (4, 26):
        c.set(wx, 11, cha[4]); c.set(wx + 1, 11, stl[4])  # rusted caster fork
        c.rect(wx, 12, wx + 1, 13, kuro[2])
        c.set(wx, 13, stl[3])
        c.hline(wx, wx + 1, 14, kuro[0])

    return c.save("jp-ogv2-in-hp-stretcher.png")


# =============================================================================
# 9. jp-ogv2-in-hp-chart-rack.png (32x32, 2x2)
# Hospital medical-record chart shelf rack in 3/4 top-down: visible steel top
# shelf depth, 3 recessed open tiers stuffed densely w/ upright manila, teal &
# red patient chart binders (slightly askew for realism) & grounded shadow
# =============================================================================
def gen_hp_chart_rack() -> Path:
    c = Canvas(32, 32)
    ibu, stl, cw, wht, kuro = R["ibushi"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    crm, strw, ced = R["cream"], R["straw"], R["cedar"]
    tel, mid, blu, til = R["teal"], R["midori"], R["blue"], R["tile"]
    red, aka, org = R["red"], R["aka"], R["orange"]

    # --- Visible Brushed/Dusty Steel 3/4 Top Shelf Roof (x=1..29, y=2..8 -> 6px top!) ---
    c.hline(2, 28, 2, stl[1])                       # material-tinted dark steel NW edge
    c.vline(1, 3, 28, stl[1])                       # left steel upright contour
    c.vline(29, 3, 28, kuro[1])                     # shaded 3/4 right contour

    for y in range(3, 8):
        c.set(2, y, cw[4])                          # sunlit left top flange
        c.set(27, y, ibu[4])                        # 3/4 right top flange
        c.set(28, y, stl[3])
        for x in range(3, 27):
            if y == 3:
                col = cw[4] if x < 18 else ibu[6]
            elif y == 7:
                col = cw[5] if x < 21 else ibu[6]   # crisp sunlit front steel lip
            else:
                col = ibu[6] if (x + y < 22) else ibu[5]
            c.set(x, y, col)

    c.hline(2, 27, 8, stl[2])                       # top shelf front fascia shadow

    # Loose askew patient chart folder + red binder resting flat on top shelf (x=5..13, y=3..6)
    c.rect(5, 4, 10, 5, strw[4])                    # manila folder flat on top roof
    c.hline(5, 9, 3, crm[6])
    c.set(10, 4, wht[6]); c.set(9, 3, red[4])       # peeking white sheet & red urgent tab
    c.hline(6, 11, 6, ibu[3])                       # folder contact shadow on steel top
    # Second stacked teal folder askew on right-top (x=18..23, y=4..6)
    c.hline(18, 22, 4, tel[4])
    c.hline(19, 23, 5, tel[3]); c.set(22, 4, wht[6])
    c.hline(19, 24, 6, ibu[3])

    # --- Cabinet Side Uprights & Shaded 3/4 Right Steel Wall (y=9..28) ---
    for y in range(9, 29):
        c.set(2, y, ibu[5] if y < 19 else ibu[4])   # left steel upright
        c.set(26, y, ibu[4])                        # front-right steel upright
        c.set(27, y, stl[3] if y < 20 else stl[2])  # 3/4 right steel side panel
        c.set(28, y, stl[2] if y < 20 else stl[1])

    # Vertical compartment dividers at x=10 & x=18; horizontal steel shelves at y=15, 21, 27
    for y0_bay in (9, 16, 22):
        y1_bay = y0_bay + (5 if y0_bay < 22 else 4)
        c.rect(3, y0_bay, 25, y1_bay, kuro[1])      # deep recessed rack shadow
        c.vline(10, y0_bay, y1_bay, stl[3])         # left-center divider plate
        c.vline(18, y0_bay, y1_bay, stl[3])         # right-center divider plate

    for sy in (15, 21, 27):
        c.hline(2, 26, sy, ibu[5])                  # sunlit steel shelf edge
        c.hline(20, 26, sy, ibu[4])

    # Department index label plates on shelf edges
    c.hline(5, 7, 15, wht[6]); c.hline(13, 15, 15, tel[4]); c.hline(21, 23, 15, red[4])
    c.hline(5, 7, 21, crm[6]); c.hline(13, 15, 21, wht[6])

    # Helper to paint an upright or slightly leaning chart binder in a shelf bay
    def binder(x_top: int, x_bot: int, y_top: int, y_bot: int, spine: RGBA, top_c: RGBA, lbl_y: int | None = None) -> None:
        steps = max(1, y_bot - y_top)
        for i, y in enumerate(range(y_top, y_bot + 1)):
            bx = round(x_top + (x_bot - x_top) * (i / steps))
            if y == y_top:
                c.set(bx, y, top_c)                 # visible 3/4 top edge of binder/pages
            elif lbl_y is not None and y == lbl_y:
                c.set(bx, y, wht[6])                # Japanese spine classification band
            else:
                c.set(bx, y, spine)

    # --- TIER 1 (y=9..14): Dense Manila, Teal & Red Binders + Leaning End Chart ---
    tier1 = [
        (3, 3, 10, crm[5], wht[6], 12),
        (4, 4, 9, strw[4], crm[6], 11),
        (5, 5, 10, tel[4], tel[5], 12),
        (6, 6, 9, tel[3], wht[6], 12),
        (7, 7, 10, crm[4], crm[6], 13),
        (8, 9, 10, red[4], red[5], 12),             # leaning red chart!
        # Mid compartment (x=11..17)
        (11, 11, 9, strw[4], wht[6], 11),
        (12, 12, 10, crm[5], crm[6], 12),
        (13, 13, 9, blu[4], til[5], 11),
        (14, 14, 10, tel[4], wht[6], 12),
        (15, 15, 9, aka[4], aka[6], 11),
        (16, 17, 10, strw[3], crm[5], 12),          # slightly askew manila chart
        # Right compartment (x=19..25)
        (19, 19, 10, tel[4], tel[5], 12),
        (20, 20, 9, mid[4], mid[6], 11),
        (21, 21, 10, crm[5], wht[6], 12),
        (22, 22, 9, red[3], red[5], 11),
        (23, 23, 10, red[4], wht[6], 12),
        (24, 25, 10, crm[4], crm[6], 13),           # leaning against right wall
    ]
    for xt, xb, yt, sp, tc, ly in tier1:
        binder(xt, xb, yt, 14, sp, tc, ly)

    # --- TIER 2 (y=16..20): Stuffed Binders w/ 1 Pulled-Out Gap & Askew Leaners ---
    tier2 = [
        (3, 3, 16, tel[3], tel[5], 18),
        (4, 4, 17, crm[5], wht[6], 19),
        (5, 5, 16, strw[4], crm[6], 18),
        (6, 6, 16, red[4], wht[6], 18),
        (7, 8, 17, mid[4], mid[6], 19),             # leaning across pulled-out gap at x=9
        # Mid compartment (x=11..17)
        (11, 11, 16, crm[4], crm[6], 18),
        (12, 12, 17, strw[3], wht[6], 19),
        (13, 13, 16, aka[4], aka[6], 18),
        (14, 14, 16, red[3], red[5], 18),
        (15, 15, 17, tel[4], tel[5], 19),
        (16, 16, 16, blu[3], wht[6], 18),
        (17, 17, 17, crm[5], crm[6], 19),
        # Right compartment (x=19..25)
        (19, 19, 16, strw[4], crm[6], 18),
        (20, 20, 17, crm[4], wht[6], 19),
        (21, 22, 16, tel[4], tel[5], 18),           # askew teal binder!
        (23, 23, 17, org[4], wht[6], 19),
        (24, 24, 16, strw[3], crm[5], 18),
        (25, 25, 16, mid[3], mid[5], 18),
    ]
    for xt, xb, yt, sp, tc, ly in tier2:
        binder(xt, xb, yt, 20, sp, tc, ly)

    # --- TIER 3 (y=22..26): Heavy Archive Chart Binders + Horizontal Stack ---
    tier3 = [
        (3, 3, 22, strw[4], crm[6], 24),
        (4, 4, 23, crm[4], wht[6], 25),
        (5, 5, 22, blu[4], til[5], 24),
        (6, 6, 22, tel[3], tel[5], 24),
        (7, 7, 23, red[3], wht[6], 25),
        (8, 8, 22, strw[3], crm[5], 24),
        (9, 9, 23, crm[5], wht[6], 25),
        # Mid compartment: flat horizontal stack of archive charts (x=11..16, y=23..26)!
        # Right compartment (x=19..25)
        (19, 19, 22, aka[4], aka[6], 24),
        (20, 20, 23, crm[5], wht[6], 25),
        (21, 21, 22, strw[4], crm[6], 24),
        (22, 22, 22, tel[4], tel[5], 24),
        (23, 24, 23, blu[3], wht[6], 25),
        (25, 25, 22, strw[3], crm[5], 24),
    ]
    for xt, xb, yt, sp, tc, ly in tier3:
        binder(xt, xb, yt, 26, sp, tc, ly)

    # Horizontal stacked archive folders in center-bottom bay (x=11..16, y=23..26)
    c.hline(11, 16, 23, crm[6]); c.set(16, 23, red[4])
    c.hline(11, 16, 24, strw[4]); c.set(12, 24, wht[6])
    c.hline(11, 16, 25, tel[4]); c.set(15, 25, wht[6])
    c.hline(11, 16, 26, strw[3])

    # --- Sturdy Steel Rack Base Feet & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 28, 28, stl[2])
    c.rect(2, 28, 4, 29, stl[3]); c.set(2, 29, kuro[1])
    c.rect(25, 28, 28, 29, stl[2]); c.set(28, 29, kuro[0])
    c.hline(5, 24, 29, kuro[0])                     # shadow directly under open kickspace

    for x in range(2, 31):
        c.shadow(x, 30, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 31, core=False)
    for y in range(20, 30):
        c.shadow(30, y, core=(y >= 25))
        if y >= 27:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-hp-chart-rack.png")


# =============================================================================
# 10. jp-ogv2-in-hp-item-locker.png (16x32, 1x2)
# Weathered slightly dented industrial-grey steel clinic locker in 3/4 top-down:
# visible dusty top roof plane, crooked/slightly ajar rusted steel door w/
# louver vents, peeling sticker & grounded floor shadow
# =============================================================================
def gen_hp_item_locker() -> Path:
    c = Canvas(16, 32)
    ibu, stl, cw, wht, kuro = R["ibushi"], R["steel"], R["coolwhite"], R["white"], R["kuro"]
    cha, aka, soil, strw = R["cha"], R["aka"], R["soil"], R["straw"]
    yel, red, tel = R["yellow"], R["red"], R["teal"]

    # --- Dusty Industrial-Grey 3/4 Top Roof Plane (x=1..13, y=3..8 -> 5px inner roof) ---
    c.hline(2, 12, 3, stl[1])                       # dark tarnished steel NW outline
    c.vline(1, 4, 28, stl[1])                       # left steel contour
    c.vline(13, 4, 28, kuro[1])                     # shaded 3/4 right contour

    for y in range(4, 8):
        c.set(2, y, ibu[6] if y < 6 else stl[5])    # dusty sunlit left roof bevel
        c.set(12, y, stl[3])                        # 3/4 right roof edge
        for x in range(3, 12):
            if y == 4:
                col = ibu[5] if x < 9 else soil[3]  # dust & rust grime along rear seam
            elif (x, y) in ((8, 5), (9, 5), (9, 6)):
                col = cha[3] if x == 9 else soil[4]  # weathered rust patch on top plane
            else:
                col = ibu[5] if (x + y < 12) else stl[4]
            c.set(x, y, col)

    # Slightly dented front roof lip (y=8: dips 1 shade at x=7..8 from an old dent!)
    c.hline(2, 6, 8, cw[4])
    c.set(7, 8, stl[3]); c.set(8, 8, cha[3])        # dented & oxidized cornice spot
    c.hline(9, 11, 8, ibu[5])
    c.set(12, 8, stl[2])

    # --- Shaded 3/4 Right Side Wall & Dark Ajar Door Interior Gap (y=9..27) ---
    for y in range(9, 28):
        c.set(2, y, ibu[5] if y < 19 else stl[4])   # left locker frame stile
        c.set(11, y, stl[3] if y < 19 else stl[2])  # front-right frame stile
        c.set(12, y, stl[2] if y not in (14, 15, 22) else cha[2])  # 3/4 right side w/ rust!

    # Dark ajar interior gap along right edge of door (x=10, y=9..26) + glints of supplies inside!
    c.vline(10, 9, 26, kuro[0])
    c.set(10, 15, tel[4]); c.set(10, 16, wht[6])    # teal vial & gauze roll glimpsed inside ajar slit!
    c.set(10, 22, strw[4])

    # --- Crooked / Slightly Ajar Weathered Steel Door (x=3..9, y=9..27) ---
    # Hinged on left (x=3, y=9..26), swinging 1px forward/down on right (x=8..9, y=10..27)!
    c.hline(3, 7, 9, kuro[1])                       # recessed top seam on left
    c.hline(8, 9, 9, ibu[5])                        # ajar door top edge jutting forward!

    for y in range(10, 27):
        for x in range(3, 10):
            if x == 9:
                # Sunlit/tarnished ajar door edge thickness
                col = cw[4] if y < 17 else ibu[4]
            elif x == 3:
                col = ibu[5] if y < 18 else stl[4]
            else:
                col = stl[4] if (x + y < 24) else ibu[3]
            c.set(x, y, col)
    # Crooked bottom door edge jutting 1px lower on right (x=6..9, y=27)
    c.hline(3, 5, 27, kuro[1])
    c.hline(6, 9, 27, ibu[3])

    # Upper & Lower Stamped Louver Vents + Rust Streaks (y=11, 13, 15 & y=24, 25)
    for vy in (11, 13, 15):
        c.hline(4, 7, vy, kuro[1])
        c.hline(4, 7, vy + 1, ibu[5])
    # Rust streak weeping down from right corner of upper louver!
    c.set(7, 12, cha[3]); c.set(7, 14, cha[3]); c.set(7, 16, aka[3])

    for vy in (23, 25):
        c.hline(4, 7, vy, kuro[1])
        c.hline(4, 7, vy + 1, stl[4])
    c.set(4, 24, cha[2]); c.set(5, 26, cha[3])

    # Subtle Diagonal Impact Dent on Lower-Left Door Panel (x=4..6, y=20..21)
    c.set(4, 20, stl[2]); c.set(5, 20, stl[2])      # dent upper shadow
    c.set(4, 21, cw[4]); c.set(5, 21, ibu[5]); c.set(6, 21, stl[2])  # dent lower catchlight

    # Peeling Faded Clinic Caution / Bio-Storage Sticker (x=4..7, y=17..19)
    c.set(4, 17, strw[5]); c.set(5, 17, yel[4]); c.set(6, 17, stl[2])  # dark shadow under curl
    c.set(7, 16, wht[6])                            # curled white dog-ear corner peeling forward!
    c.set(4, 18, yel[4]); c.set(5, 18, red[3]); c.set(6, 18, strw[4])  # faded red mark
    c.set(4, 19, strw[4]); c.set(5, 19, strw[3])

    # Tarnished Recessed Latch Handle on Right of Ajar Door (x=8..9, y=18..20)
    c.set(8, 18, kuro[1]); c.set(9, 18, wht[6])
    c.set(8, 19, cha[3]); c.set(9, 19, stl[5])
    c.set(8, 20, kuro[1]); c.set(9, 20, stl[3])

    # --- Rusted Steel Legs / Kickbase & Grounded Floor Shadow (y=28..31) ---
    c.hline(2, 12, 28, stl[2])
    c.set(3, 28, cha[2]); c.set(11, 28, cha[1])     # rusted base corners
    c.rect(2, 28, 3, 29, stl[2]); c.set(2, 29, kuro[1])
    c.rect(11, 28, 12, 29, stl[1]); c.set(12, 29, kuro[0])
    c.hline(4, 10, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 26))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-hp-item-locker.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    built = [
        gen_hs_aed(),
        gen_hs_drug_drawers(),
        gen_hs_overbed_table(),
        gen_hs_patient_locker(),
        gen_hs_sharps_bin(),
        gen_hs_stretcher(),
        gen_hs_toy_shelf(),
        gen_hp_stretcher(),
        gen_hp_chart_rack(),
        gen_hp_item_locker(),
    ]
    for p in built:
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
