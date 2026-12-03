#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c40_modern_in2.

Generates 6 modern_city department-store, home & laundry interior 3/4 top-down sprites:
  1. mc-ogv2-in-r10-dept-eyewear-tower.png   (16x32, 1x2) - Rotating acrylic/chrome sunglasses display tower
  2. mc-ogv2-in-r10-dept-gift-wrap.png       (32x32, 2x2) - Boutique gift-wrapping counter w/ boxes, spools & roll slot
  3. mc-ogv2-in-r10-dept-nail-bar.png        (32x32, 2x2) - Stepped white-marble & pastel-rose nail polish display bar
  4. mc-ogv2-in-r10-home-washing-machine.png (16x32, 1x2) - Modern 3/4 front-load drum washer w/ detergent bottle & LEDs
  5. mc-ogv2-in-r10-school-cleaning-locker.png (16x32, 1x2) - Classroom 3/4 steel/wood cleaning locker w/ bucket & duster
  6. mc-ogv2-in-r11-svc-dryer-stack.png      (32x48, 2x3) - Commercial 2x2 stacked stainless/white coin tumbler dryer bank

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
# 1. mc-ogv2-in-r10-dept-eyewear-tower.png (16x32, 1x2)
# Boutique 3/4 rotating acrylic/brushed-chrome sunglasses display tower
# =============================================================================
def gen_dept_eyewear_tower() -> Path:
    c = Canvas(16, 32)
    stl, kur, gls = R["steel"], R["kuro"], R["glass"]
    wht, cw, crm = R["white"], R["coolwhite"], R["cream"]
    yel, org, pnk, red, nav, cha = R["yellow"], R["orange"], R["pink"], R["red"], R["navy"], R["cha"]

    # --- 3/4 Circular Mirror & Brushed-Chrome Top Crown (x=2..13, y=1..6 = 6px top depth) ---
    c.hline(5, 10, 1, stl[1])  # smooth dark steel rear contour
    c.set(3, 2, stl[1]); c.set(4, 2, stl[2]); c.hline(5, 8, 2, wht[6]); c.hline(9, 10, 2, stl[5]); c.set(11, 2, stl[2]); c.set(12, 2, stl[1])

    # Elliptical 3/4 angled top mirror disc w/ warm retail spotlight sheen (y=3..4)
    c.set(2, 3, stl[1]); c.set(3, 3, stl[6])
    c.set(4, 3, gls[6]); c.set(5, 3, wht[6]); c.set(6, 3, yel[5]); c.set(7, 3, wht[6])
    c.set(8, 3, gls[5]); c.set(9, 3, gls[4]); c.set(10, 3, gls[5]); c.set(11, 3, gls[3])
    c.set(12, 3, stl[4]); c.set(13, 3, stl[1])

    c.set(2, 4, stl[1]); c.set(3, 4, wht[6])
    c.set(4, 4, gls[5]); c.set(5, 4, gls[6]); c.set(6, 4, crm[6]); c.set(7, 4, gls[5])
    c.set(8, 4, gls[4]); c.set(9, 4, crm[5]); c.set(10, 4, gls[3]); c.set(11, 4, gls[2])
    c.set(12, 4, stl[3]); c.set(13, 4, stl[1])

    # Front brushed-chrome crown lip & warm downlight ring (y=5..6)
    c.set(3, 5, stl[1]); c.hline(4, 8, 5, wht[6]); c.hline(9, 11, 5, stl[5]); c.set(12, 5, stl[1])
    c.set(4, 6, kur[1]); c.hline(5, 7, 6, yel[5]); c.hline(8, 10, 6, crm[5]); c.set(11, 6, kur[1])

    # --- Rotating Frosted-Acrylic & Brushed-Chrome Spine + Side Display Wings (y=7..22) ---
    for y in range(7, 23):
        # Acrylic side wing panels (x=3..5 and x=10..12)
        c.set(3, y, gls[3] if y % 2 == 0 else stl[3])
        c.set(4, y, cw[5] if y < 14 else cw[4])
        c.set(5, y, gls[6] if y < 15 else cw[4])
        # Illuminated central brushed-chrome & warm retail core column (x=6..9)
        c.set(6, y, stl[4])
        c.set(7, y, wht[6] if y < 16 else crm[6])
        c.set(8, y, crm[5] if y % 3 != 0 else stl[6])
        c.set(9, y, stl[3])
        # Right acrylic wing panel
        c.set(10, y, cw[3])
        c.set(11, y, gls[4] if y < 14 else cw[2])
        c.set(12, y, stl[2])

    # Helper to place crisp 3/4 sunglasses on a tier + angled side-wing temple hooks
    def paint_sunglasses_tier(
        ty: int,
        brow_col: tuple[int, int, int, int],
        lens_dk: tuple[int, int, int, int],
        lens_glint: tuple[int, int, int, int],
        bridge_col: tuple[int, int, int, int],
        side_col: tuple[int, int, int, int],
    ) -> None:
        # Angled side-rack sunglasses peeking on left (x=2) & right (x=13)
        c.set(2, ty, brow_col); c.set(2, ty + 1, side_col)
        c.set(13, ty, brow_col); c.set(13, ty + 1, lens_dk)
        # Front-facing pair: left lens (x=4..6), nose bridge (x=7..8), right lens (x=9..11)
        c.hline(4, 6, ty, brow_col)
        c.set(7, ty, bridge_col); c.set(8, ty, bridge_col)
        c.hline(9, 11, ty, brow_col)
        # Tinted lenses w/ diagonal boutique reflection glint
        c.set(4, ty + 1, lens_glint); c.set(5, ty + 1, lens_dk); c.set(6, ty + 1, lens_dk)
        c.set(9, ty + 1, lens_glint); c.set(10, ty + 1, lens_dk); c.set(11, ty + 1, lens_dk)

    # 4 Boutique Eyewear Tiers: Dark Aviator, Warm Amber, Rose-Ruby, Polarized Cobalt
    paint_sunglasses_tier(8,  cha[2], gls[0], gls[5], yel[5], gls[2])
    paint_sunglasses_tier(12, cha[3], org[3], yel[5], yel[4], org[4])
    paint_sunglasses_tier(16, red[1], pnk[2], pnk[5], crm[6], pnk[3])
    paint_sunglasses_tier(20, kur[1], nav[1], gls[6], stl[6], nav[3])

    # --- Rotating Chrome Turntable Collar & 3/4 Boutique Pedestal Base (y=23..29) ---
    # Chrome rotating bearing collar (x=5..10, y=23..24)
    c.set(5, 23, stl[1]); c.set(6, 23, stl[6]); c.set(7, 23, wht[6]); c.set(8, 23, stl[5]); c.set(9, 23, stl[3]); c.set(10, 23, stl[1])
    c.set(5, 24, stl[1]); c.set(6, 24, stl[4]); c.set(7, 24, stl[5]); c.set(8, 24, stl[3]); c.set(9, 24, stl[2]); c.set(10, 24, stl[1])

    # 3/4 Round Pedestal Top Surface (x=2..13, y=25..27) w/ warm retail lighting highlight
    c.set(3, 25, stl[1]); c.set(4, 25, cw[4]); c.hline(5, 10, 25, stl[4]); c.set(11, 25, cw[2]); c.set(12, 25, stl[1])
    c.set(2, 26, stl[1]); c.set(3, 26, wht[6]); c.set(4, 26, crm[6]); c.hline(5, 8, 26, wht[5])
    c.hline(9, 11, 26, cw[4]); c.set(12, 26, stl[4]); c.set(13, 26, stl[1])

    c.set(2, 27, stl[0]); c.hline(3, 7, 27, stl[6]); c.hline(8, 11, 27, stl[4]); c.set(12, 27, stl[3]); c.set(13, 27, stl[0])

    # Pedestal vertical front rim & dark steel base contour (y=28..29)
    c.set(2, 28, stl[0]); c.hline(3, 6, 28, stl[4]); c.hline(7, 10, 28, stl[2]); c.hline(11, 12, 28, kur[2]); c.set(13, 28, stl[0])
    c.hline(3, 12, 29, kur[0])

    # --- Grounded Floor Contact Shadow (y=28..31) ---
    c.shadow(2, 29, core=True); c.shadow(13, 29, core=True); c.shadow(14, 28, core=False); c.shadow(14, 29, core=False)
    for x in range(3, 14):
        c.shadow(x, 30, core=(4 <= x <= 12))
    for x in range(5, 12):
        c.shadow(x, 31, core=False)

    return c.save("mc-ogv2-in-r10-dept-eyewear-tower.png")


# =============================================================================
# 2. mc-ogv2-in-r10-dept-gift-wrap.png (32x32, 2x2)
# Chic department-store 3/4 gift-wrapping counter w/ boxes, ribbon spools & roll slot
# =============================================================================
def gen_dept_gift_wrap() -> Path:
    c = Canvas(32, 32)
    dw, wood, ced = R["darkwood"], R["wood"], R["cedar"]
    mpl, aka, red = R["maple"], R["aka"], R["red"]
    crm, kin, wht = R["cream"], R["kinari"], R["white"]
    yel, org, blu, grn, pnk, stl = R["yellow"], R["orange"], R["blue"], R["green"], R["pink"], R["steel"]

    # --- Broad Cream & Maple 3/4 Tabletop (x=1..30, y=5..14 = 10px visible top depth) ---
    c.hline(2, 29, 5, dw[0])
    for y in range(6, 13):
        c.set(1, y, dw[0])
        c.set(30, y, dw[0])
        for x in range(2, 30):
            # Maple wood perimeter frame around warm cream boutique crafting mat
            if y == 6:
                col = ced[6] if x < 20 else ced[5]
            elif x in (2, 3):
                col = ced[6] if x == 2 else ced[5]
            elif x in (28, 29):
                col = wood[6] if x == 28 else wood[5]
            else:
                # Warm cream-ivory tabletop surface w/ subtle diagonal sheen
                if x + y * 2 in (26, 27, 28):
                    col = wht[6]
                elif y == 7 or x == 4:
                    col = crm[4]  # crisp inset bevel inside maple border
                else:
                    col = crm[6] if x < 19 else crm[5]
            c.set(x, y, col)

    # Beveled overhanging maple bullnose lip (y=13..14)
    c.set(1, 13, dw[0]); c.set(30, 13, dw[0])
    c.hline(2, 19, 13, ced[6])
    c.hline(20, 29, 13, ced[5])

    c.set(1, 14, dw[0]); c.set(30, 14, dw[0])
    c.hline(2, 18, 14, wood[6])
    c.hline(19, 29, 14, wood[5])

    # --- Countertop Props: Crimson & Sky-Blue Gift Boxes w/ Bows, Ribbon Spools, Scissors ---
    # 1) Neatly wrapped Crimson Gift Box w/ Gold Cross-Ribbon & Bow (x=4..10, y=3..10)
    c.hline(5, 11, 10, crm[2])          # tabletop contact shadow
    c.vline(11, 6, 10, crm[3])
    # 3/4 Top of crimson gift box (y=5..7)
    c.rect(4, 5, 10, 7, red[4])
    c.hline(4, 10, 5, red[5])
    # Front vertical face of crimson box (y=8..9)
    c.rect(4, 8, 10, 9, red[2])
    c.hline(4, 6, 8, red[3]); c.hline(8, 10, 8, red[3])
    # Gold cross-ribbon + 2-loop fluffy bow at top (x=7, y=3..9)
    c.vline(7, 5, 9, yel[5])
    c.hline(4, 10, 6, yel[5])
    c.set(6, 3, yel[4]); c.set(8, 3, yel[4])
    c.set(5, 4, yel[5]); c.set(6, 4, wht[6]); c.set(7, 4, org[4]); c.set(8, 4, yel[5]); c.set(9, 4, yel[3])

    # 2) Neatly wrapped Sky-Blue Gift Box w/ Pearl-Pink Bow (x=12..16, y=6..11)
    c.hline(13, 17, 11, crm[2])         # tabletop contact shadow
    c.rect(12, 7, 16, 8, blu[5])        # 3/4 sky-blue top
    c.rect(12, 9, 16, 10, blu[3])       # sky-blue front face
    c.vline(14, 7, 10, wht[6])          # white vertical ribbon
    c.hline(12, 16, 8, wht[6])          # horizontal ribbon
    c.set(13, 6, pnk[5]); c.set(14, 6, wht[6]); c.set(15, 6, pnk[4])  # dainty bow on top

    # 3) Three Colorful Upright Ribbon Spools + Uncurling Ribbon Tail (x=18..26, y=3..8)
    # Spool A: Emerald green (x=18..20, y=4..7)
    c.hline(18, 20, 8, crm[2])
    c.hline(18, 20, 4, ced[6]); c.set(19, 4, dw[2])  # wooden spool top + center hole
    c.rect(18, 5, 20, 6, grn[4]); c.set(18, 5, grn[5])
    c.hline(18, 20, 7, ced[5])
    # Spool B: Rose-magenta (x=21..23, y=3..6)
    c.hline(21, 23, 7, crm[2])
    c.hline(21, 23, 3, ced[6]); c.set(22, 3, dw[2])
    c.rect(21, 4, 23, 5, pnk[4]); c.set(21, 4, pnk[5])
    c.hline(21, 23, 6, ced[5])
    # Spool C: Golden-amber (x=24..26, y=4..7)
    c.hline(24, 26, 8, crm[2])
    c.hline(24, 26, 4, ced[6]); c.set(25, 4, dw[2])
    c.rect(24, 5, 26, 6, org[4]); c.set(24, 5, yel[5])
    c.hline(24, 26, 7, ced[5])
    # Loose curling rose ribbon tail across tabletop (x=18..21, y=9..11)
    c.set(21, 7, pnk[4]); c.set(20, 8, pnk[4]); c.set(19, 9, pnk[5]); c.set(18, 10, pnk[4]); c.set(19, 11, pnk[3])

    # 4) Tailor's Silver & Brass Scissors on Right (x=22..27, y=9..11)
    c.set(22, 9, yel[5]); c.set(23, 9, org[4])   # upper brass handle loop
    c.set(22, 11, yel[4]); c.set(23, 11, org[3]) # lower brass handle loop
    c.set(24, 10, stl[5])                        # pivot screw
    c.set(25, 9, wht[6]); c.set(26, 9, stl[5]); c.set(27, 9, stl[4])    # upper blade
    c.set(25, 10, stl[4]); c.set(26, 11, stl[5]); c.set(27, 11, stl[3]) # lower blade

    # --- Paneled Burgundy & Cream Counter Front w/ Gift-Paper Roll Slot (x=2..29, y=15..28) ---
    c.rect(2, 15, 29, 25, mpl[2])
    c.hline(2, 29, 15, dw[0])       # deep overhang shadow under tabletop lip
    c.hline(3, 28, 16, mpl[1])
    c.vline(2, 15, 26, dw[0])
    c.vline(29, 15, 26, dw[0])

    # Burgundy pilasters w/ brass corbel studs (left x=3, center x=15, right x=28)
    c.vline(3, 16, 25, mpl[4]); c.set(3, 16, yel[5])
    c.vline(15, 16, 25, mpl[3]); c.set(15, 16, yel[4])
    c.vline(28, 16, 25, mpl[1]); c.set(28, 16, yel[3])

    # Left Boutique Cream-and-Gold Molded Panel (x=4..14, y=17..25)
    c.hline(4, 14, 17, mpl[0])
    c.vline(4, 17, 25, mpl[0])
    c.hline(4, 14, 25, mpl[4])
    c.vline(14, 17, 25, mpl[4])

    c.rect(5, 18, 13, 24, crm[5])
    c.hline(5, 13, 18, wht[6])
    c.vline(5, 18, 24, wht[6])
    c.hline(6, 13, 24, crm[3])
    c.vline(13, 19, 24, crm[3])
    # Boutique gold diamond crest in center of cream panel
    c.set(9, 20, yel[5])
    c.set(8, 21, yel[5]); c.set(9, 21, wht[6]); c.set(10, 21, yel[3])
    c.set(9, 22, org[3])

    # Right Recessed Gift-Paper Roll Dispenser Slot (x=16..27, y=17..25)
    c.rect(16, 17, 27, 24, dw[1])    # recessed dark cabinet cavity
    c.hline(16, 27, 17, dw[0])
    c.hline(16, 27, 25, mpl[4])      # bottom burgundy trim rail

    # Roll 1 (Upper, y=18..20): Crimson & Gold Striped Wrapping Paper Roll + Chrome Tear Bar
    c.vline(17, 18, 20, stl[5])      # left chrome spindle bracket
    c.vline(26, 18, 20, stl[3])      # right chrome spindle bracket
    for x in range(18, 26):
        stripe = (x % 3 == 0)
        c.set(x, 18, yel[5] if stripe else red[5])
        c.set(x, 19, yel[4] if stripe else red[3])
    c.hline(18, 25, 20, stl[6])      # gleaming serrated silver cutter bar

    # Roll 2 (Lower, y=22..24): Sky-Blue & Pearl Polka Wrapping Paper Roll + Chrome Tear Bar
    c.vline(17, 22, 24, stl[5])
    c.vline(26, 22, 24, stl[3])
    for x in range(18, 26):
        dot = (x % 2 == 0)
        c.set(x, 22, wht[6] if dot else blu[5])
        c.set(x, 23, blu[4] if dot else blu[3])
    c.hline(18, 25, 24, stl[5])      # lower silver cutter bar

    # Stepped Maple & Burgundy Base Plinth (x=1..30, y=26..28)
    c.set(1, 26, dw[0]); c.set(30, 26, dw[0])
    c.hline(2, 18, 26, ced[5])
    c.hline(19, 29, 26, wood[5])

    c.set(1, 27, dw[0]); c.set(30, 27, dw[0])
    c.hline(2, 17, 27, mpl[2])
    c.hline(18, 29, 27, mpl[1])
    c.hline(1, 30, 28, dw[0])

    # --- Grounded Floor Shadow (y=29..30 + right cast x=30..31) ---
    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("mc-ogv2-in-r10-dept-gift-wrap.png")


# =============================================================================
# 3. mc-ogv2-in-r10-dept-nail-bar.png (32x32, 2x2)
# Cosmetics boutique 3/4 stepped white-marble & pastel-rose nail polish display bar
# =============================================================================
def gen_dept_nail_bar() -> Path:
    c = Canvas(32, 32)
    pnk, wht, cw, kin = R["pink"], R["white"], R["coolwhite"], R["kinari"]
    red, org, yel, nav, teal, gls = R["red"], R["orange"], R["yellow"], R["navy"], R["teal"], R["glass"]
    kur, stn, crm, mpl = R["kuro"], R["stone"], R["cream"], R["maple"]

    plum_dk = pnk[0]  # #3c1c38 warm dark plum-rose contour (zero #000000)

    # --- Stepped 3/4 Terraced Risers + White-Marble Testing Counter (y=1..15) ---
    # Rear Tier 1 marble & pastel-rose shelf (x=3..28, y=3..6)
    c.hline(4, 27, 2, plum_dk)
    c.set(3, 3, plum_dk); c.hline(4, 18, 3, wht[6]); c.hline(19, 27, 3, pnk[5]); c.set(28, 3, plum_dk)
    c.set(3, 4, plum_dk); c.hline(4, 27, 4, wht[5]); c.set(28, 4, plum_dk)
    c.set(3, 5, plum_dk); c.hline(4, 27, 5, pnk[5]); c.set(28, 5, plum_dk)
    # Tier 1 vertical pastel-rose riser face (y=6)
    c.set(2, 6, plum_dk); c.hline(3, 18, 6, pnk[4]); c.hline(19, 28, 6, pnk[3]); c.set(29, 6, plum_dk)

    # Middle Tier 2 stepped shelf (x=2..29, y=7..10)
    c.set(2, 7, plum_dk); c.hline(3, 19, 7, wht[6]); c.hline(20, 28, 7, wht[5]); c.set(29, 7, plum_dk)
    c.set(2, 8, plum_dk); c.hline(3, 28, 8, pnk[5]); c.set(29, 8, plum_dk)
    c.set(2, 9, plum_dk); c.hline(3, 28, 9, wht[6]); c.set(29, 9, plum_dk)
    # Tier 2 vertical pastel-rose & champagne-gold riser face (y=10)
    c.set(1, 10, plum_dk); c.hline(2, 17, 10, pnk[4]); c.hline(18, 29, 10, pnk[3]); c.set(30, 10, plum_dk)

    # Helper to place a gleaming 2x4 miniature nail-polish bottle (cap + jewel glass body)
    def bottle(bx: int, by: int, cap: tuple[int, int, int, int], hi: tuple[int, int, int, int], body: tuple[int, int, int, int]) -> None:
        c.set(bx, by, cap); c.set(bx + 1, by, kur[1])
        c.set(bx, by + 1, cap); c.set(bx + 1, by + 1, kur[2])
        c.set(bx, by + 2, wht[6]); c.set(bx + 1, by + 2, hi)
        c.set(bx, by + 3, hi); c.set(bx + 1, by + 3, body)

    # 7 Gleaming Nail-Polish Bottles along Upper Tier 1 (y=1..4)
    tier1_bottles = [
        (5,  kur[2], red[4],  red[2]),   # Ruby
        (8,  yel[4], org[5],  org[3]),   # Coral-Tangerine
        (11, kur[2], pnk[5],  pnk[3]),   # Pastel Rose
        (14, yel[5], nav[5],  nav[3]),   # Lavender-Periwinkle
        (17, kur[2], yel[5],  yel[3]),   # Champagne Gold
        (20, kur[2], teal[5], teal[3]),  # Mint-Aqua
        (23, yel[4], crm[6],  kin[3]),   # Cream-Nude
        (26, kur[2], mpl[5],  mpl[3]),   # Deep Berry
    ]
    for bx, cap_c, hi_c, bd_c in tier1_bottles:
        bottle(bx, 1, cap_c, hi_c, bd_c)

    # 7 Staggered Nail-Polish Bottles along Lower Stepped Tier 2 (y=5..8)
    tier2_bottles = [
        (4,  yel[4], pnk[5],  pnk[4]),   # Ballet Pink
        (7,  kur[2], red[5],  red[3]),   # Scarlet
        (10, yel[5], crm[6],  crm[4]),   # Pearl Ivory
        (13, kur[2], gls[6],  gls[4]),   # Ice Blue
        (16, yel[4], org[4],  red[3]),   # Sunset Coral
        (19, kur[2], nav[5],  pnk[3]),   # Lilac Mauve
        (22, yel[5], yel[5],  org[4]),   # Rose-Gold Shimmer
        (25, kur[2], pnk[4],  mpl[3]),   # Plum Wine
    ]
    for bx, cap_c, hi_c, bd_c in tier2_bottles:
        bottle(bx, 5, cap_c, hi_c, bd_c)

    # --- Front White-Marble Manicure Countertop Deck (x=1..30, y=11..15 = 5px front deck) ---
    for y in range(11, 14):
        c.set(1, y, plum_dk); c.set(30, y, plum_dk)
        for x in range(2, 30):
            # Subtle Carrara grey-lavender veining across white marble
            if (x, y) in ((5, 11), (6, 12), (14, 11), (15, 12), (20, 13), (27, 12)):
                col = cw[3]
            elif x < 20:
                col = wht[6] if y < 13 else wht[5]
            else:
                col = wht[5] if y < 13 else cw[4]
            c.set(x, y, col)

    # Countertop Manicure Props:
    # 1) Plush pastel-rose manicure hand cushion on left (x=5..10, y=11..12)
    c.hline(5, 10, 11, pnk[5]); c.set(6, 11, wht[6])
    c.hline(5, 10, 12, pnk[4]); c.hline(5, 10, 13, cw[3])
    # 2) Color-swatch fan wheel in center (x=14..17, y=11..12)
    c.set(14, 12, red[4]); c.set(15, 11, pnk[5]); c.set(16, 11, yel[5]); c.set(17, 12, gls[5])
    c.hline(15, 16, 12, wht[6])
    # 3) Sleek curved UV gel-curing lamp dome on right (x=22..26, y=11..13)
    c.hline(23, 25, 11, wht[6])
    c.set(22, 12, wht[6]); c.hline(23, 25, 12, pnk[5]); c.set(26, 12, cw[3])
    c.set(22, 13, cw[3]); c.set(23, 13, gls[6]); c.set(24, 13, nav[5]); c.set(25, 13, gls[5]); c.set(26, 13, cw[2])

    # Glossy white-marble & rose-gold overhanging front bullnose lip (y=14..15)
    c.set(1, 14, plum_dk); c.set(30, 14, plum_dk)
    c.hline(2, 20, 14, wht[6]); c.hline(21, 29, 14, wht[5])

    c.set(1, 15, plum_dk); c.set(30, 15, plum_dk)
    c.hline(2, 17, 15, yel[5]); c.hline(18, 29, 15, org[4])  # gleaming champagne/rose-gold trim strip

    # --- Sleek Pearl & Pastel-Rose Lower Drawer Cabinet (x=2..29, y=16..28) ---
    c.rect(2, 16, 29, 26, wht[5])
    c.hline(2, 29, 16, plum_dk)     # crisp overhang shadow under marble lip
    c.vline(2, 16, 27, plum_dk)
    c.vline(29, 16, 27, plum_dk)

    # Pearl-white side pilasters & center divider (x=3, x=15..16, x=28)
    c.vline(3, 17, 26, wht[6])
    c.vline(15, 17, 26, cw[3]); c.vline(16, 17, 26, wht[6])
    c.vline(28, 17, 26, cw[3])

    # 2x2 Sleek Pastel-Rose Blush Drawers (left x=4..14, right x=17..27; rows y=17..21 & y=22..26)
    for dy0 in (17, 22):
        for dx0, dx1 in ((4, 14), (17, 27)):
            is_left = (dx0 == 4)
            c.hline(dx0, dx1, dy0, pnk[2])        # recessed top shadow groove
            c.hline(dx0, dx1, dy0 + 1, pnk[5] if is_left else kin[5])
            c.rect(dx0, dy0 + 2, dx1, dy0 + 3, pnk[5] if is_left else pnk[4])
            c.hline(dx0, dx1, dy0 + 4, pnk[3])    # drawer bottom bevel
            c.vline(dx0, dy0 + 1, dy0 + 3, wht[6] if is_left else pnk[5])
            c.vline(dx1, dy0 + 1, dy0 + 4, pnk[3])
            # Gleaming champagne-gold drawer pull bar
            mx = (dx0 + dx1) // 2
            c.set(mx - 1, dy0 + 2, wht[6])
            c.set(mx, dy0 + 2, yel[5])
            c.set(mx + 1, dy0 + 2, yel[4])
            c.hline(mx - 1, mx + 1, dy0 + 3, pnk[2])

    # Recessed Rose-Gold & Dark Plum Toe-Kick Plinth (x=2..29, y=27..28)
    c.set(2, 27, plum_dk); c.hline(3, 17, 27, yel[4]); c.hline(18, 28, 27, org[3]); c.set(29, 27, plum_dk)
    c.hline(2, 29, 28, plum_dk)

    # --- Grounded Floor Shadow (y=29..30 + right cast x=30..31) ---
    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("mc-ogv2-in-r10-dept-nail-bar.png")


# =============================================================================
# 4. mc-ogv2-in-r10-home-washing-machine.png (16x32, 1x2)
# Modern 3/4 front-load drum washing machine w/ detergent bottle, dial & cyan LEDs
# =============================================================================
def gen_home_washing_machine() -> Path:
    c = Canvas(16, 32)
    wht, cw, stl, kur = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    gls, blu, org, grn, nav = R["glass"], R["blue"], R["orange"], R["green"], R["navy"]

    edge_dk = kur[1]  # #201e30 crisp dark slate appliance contour (zero #000000)

    # --- Visible 3/4 White/Silver Enamel Top Deck (x=1..14, y=3..8 = 6px flat top + sloped fascia) ---
    c.hline(2, 13, 3, edge_dk)
    for y in range(4, 8):
        c.set(1, y, edge_dk)
        c.set(14, y, edge_dk)
        for x in range(2, 14):
            if y == 4:
                col = wht[6] if x < 10 else cw[5]
            elif x in (2, 13):
                col = wht[6] if x == 2 else cw[3]
            elif y == 5 and 4 <= x <= 11:
                col = cw[4]  # subtle stamped top-lid recess seam
            else:
                col = wht[6] if x < 9 else cw[5]
            c.set(x, y, col)

    # Tiny Aqua Detergent Bottle w/ Coral Measuring Cap resting on 3/4 Top (x=3..6, y=1..6)
    c.hline(4, 5, 1, org[3])                          # coral cap top contour
    c.set(4, 2, org[5]); c.set(5, 2, org[4])          # bright coral measuring cap
    c.set(3, 3, blu[2]); c.set(4, 3, gls[6]); c.set(5, 3, blu[5]); c.set(6, 3, blu[3])
    c.set(3, 4, blu[3]); c.set(4, 4, wht[6]); c.set(5, 4, blu[4]); c.set(6, 4, blu[2])  # white label + side handle
    c.set(3, 5, blu[2]); c.set(4, 5, blu[4]); c.set(5, 5, blu[3]); c.set(6, 5, blu[1])
    c.hline(3, 7, 6, cw[2])                           # crisp contact shadow on washer top

    # --- Angled 3/4 Control Fascia w/ Detergent Drawer, Chrome Dial & Cyan LEDs (y=8..11) ---
    c.set(1, 8, edge_dk); c.hline(2, 10, 8, wht[6]); c.hline(11, 13, 8, cw[5]); c.set(14, 8, edge_dk)

    # Sloped silver-white fascia rows (y=9..10)
    c.set(1, 9, edge_dk); c.set(14, 9, edge_dk)
    c.set(1, 10, edge_dk); c.set(14, 10, edge_dk)
    # Detergent dispenser drawer on left (x=2..5, y=9..10)
    c.hline(2, 5, 9, wht[5])
    c.set(2, 10, wht[5]); c.hline(3, 4, 10, cw[1]); c.set(5, 10, cw[4])
    # Center brushed-chrome rotary program dial (x=6..8, y=9..10)
    c.set(6, 9, cw[4]); c.set(7, 9, wht[6]); c.set(8, 9, stl[5])
    c.set(6, 10, cw[3]); c.set(7, 10, stl[5]); c.set(8, 10, stl[2])
    # Right dark digital panel w/ glowing cyan status LEDs & green start dot (x=9..13, y=9..10)
    c.set(9, 9, cw[3]); c.set(9, 10, cw[3])
    c.rect(10, 9, 13, 10, gls[0])
    c.set(10, 9, gls[6]); c.set(11, 9, gls[5]); c.set(13, 9, grn[5])
    c.set(10, 10, gls[4]); c.set(12, 10, gls[5])

    # Fascia under-seam bevel (y=11)
    c.set(1, 11, edge_dk); c.hline(2, 13, 11, cw[2]); c.set(14, 11, edge_dk)

    # --- Front White Enamel Cabinet & Recessed Circular Chrome Porthole Door (y=12..28) ---
    for y in range(12, 27):
        c.set(1, y, edge_dk)
        c.set(14, y, edge_dk)
        c.set(2, y, wht[6] if y < 22 else wht[5])
        for x in range(3, 13):
            c.set(x, y, wht[5] if x < 9 else cw[5])
        c.set(13, y, cw[3])

    # Circular 10x10 Glass Porthole Drum Door (x=3..12, y=13..22)
    for dy in range(13, 23):
        for dx in range(3, 13):
            # Distance from center (7.5, 17.5) for crisp pixel-circle ring
            dist2 = (dx - 7.5) ** 2 + (dy - 17.5) ** 2
            if dist2 > 23.0:
                continue
            elif dist2 >= 13.0:
                # Outer contour + brushed-chrome bezel ring
                if dist2 >= 19.5:
                    c.set(dx, dy, stl[1] if dy >= 17 else stl[2])
                else:
                    c.set(dx, dy, wht[6] if (dx + dy < 24) else (stl[5] if dx < 9 else stl[3]))
            else:
                # Recessed dark stainless drum + soapy turquoise water & foam swirl
                if (dx, dy) in ((6, 15), (5, 16)):
                    c.set(dx, dy, wht[6])        # crisp curved glass highlight
                elif (dx, dy) in ((7, 15), (6, 16)):
                    c.set(dx, dy, gls[6])
                elif dy <= 17:
                    c.set(dx, dy, gls[0] if (dx + dy) % 2 == 0 else nav[0])
                elif dy == 18:
                    # Frothy white soap-bubble crest across mid-lower drum
                    c.set(dx, dy, wht[6] if dx in (6, 8, 9) else gls[6])
                elif dy == 19:
                    c.set(dx, dy, gls[5] if dx < 9 else gls[4])
                else:
                    c.set(dx, dy, gls[4] if dx in (6, 7) else gls[3])

    # Chrome porthole latch handle on right (x=12, y=17..18)
    c.set(12, 17, stl[6]); c.set(12, 18, stl[2])

    # Lower right pump-filter service hatch (x=10..12, y=24..25)
    c.rect(10, 24, 12, 25, cw[4])
    c.hline(10, 12, 24, cw[2])

    # Recessed lower kickplate & leveling feet (y=27..29)
    c.set(1, 27, edge_dk); c.hline(2, 13, 27, cw[2]); c.set(14, 27, edge_dk)
    c.hline(1, 14, 28, edge_dk)
    c.set(2, 29, kur[0]); c.set(3, 29, stl[2])
    c.set(12, 29, stl[2]); c.set(13, 29, kur[0])

    # --- Grounded Floor Contact Shadow (y=29..30 + right cast x=14..15) ---
    for x in range(2, 15):
        c.shadow(x, 29, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 30, core=False)
    for y in range(22, 29):
        c.shadow(14, y, core=(y >= 25))
        if y >= 26:
            c.shadow(15, y, core=False)

    return c.save("mc-ogv2-in-r10-home-washing-machine.png")


# =============================================================================
# 5. mc-ogv2-in-r10-school-cleaning-locker.png (16x32, 1x2)
# Classic KR/JP school classroom 3/4 wooden/steel cleaning locker w/ bucket & duster
# =============================================================================
def gen_school_cleaning_locker() -> Path:
    c = Canvas(16, 32)
    stl, cw, ibu, kur = R["steel"], R["coolwhite"], R["ibushi"], R["kuro"]
    dw, ced, wood = R["darkwood"], R["cedar"], R["wood"]
    blu, gls, yel, org, wht, red = R["blue"], R["glass"], R["yellow"], R["orange"], R["white"], R["red"]

    edge_dk = kur[0]  # #14121f dark slate-iron contour (zero #000000)

    # --- Visible 3/4 Flat Wooden/Steel Top Deck (x=1..14, y=3..8 = 6px visible top depth) ---
    # Classic classroom locker w/ warm beech/cedar protective top board over powder-coated steel body
    c.hline(2, 13, 3, dw[0])
    for y in range(4, 8):
        c.set(1, y, dw[0])
        c.set(14, y, dw[0])
        for x in range(2, 14):
            if y == 4:
                col = ced[6] if x < 10 else ced[5]
            elif y == 7:
                col = ced[6] if x < 9 else ced[5]  # sunlit front wooden top bevel
            else:
                col = ced[5] if x < 9 else wood[6]
            c.set(x, y, col)
    # Brushed-steel upper cabinet collar directly under wooden top slab (y=8)
    c.set(1, 8, edge_dk); c.hline(2, 9, 8, stl[5]); c.hline(10, 13, 8, stl[4]); c.set(14, 8, edge_dk)

    # --- Top Surface Props: Small Blue Classroom Bucket + Folded Yellow Duster Cloth ---
    # 1) Small blue plastic water bucket on left (x=3..7, y=1..6)
    c.hline(4, 6, 1, blu[3])
    c.set(3, 2, blu[5]); c.set(4, 2, gls[5]); c.set(5, 2, blu[1]); c.set(6, 2, blu[2]); c.set(7, 2, blu[4])
    c.set(3, 3, blu[5]); c.set(4, 3, blu[4]); c.set(5, 3, blu[4]); c.set(6, 3, blu[3]); c.set(7, 3, stl[6])  # wire bail glint at x=7
    c.set(4, 4, blu[5]); c.set(5, 4, blu[4]); c.set(6, 4, blu[2])
    c.set(4, 5, blu[4]); c.set(5, 5, blu[3]); c.set(6, 5, blu[2])
    c.hline(4, 7, 6, wood[3])  # bucket contact shadow on beechwood top

    # 2) Folded yellow & coral classroom duster cloth on right (x=8..12, y=4..6)
    c.hline(9, 12, 4, yel[5])
    c.set(8, 5, yel[5]); c.hline(9, 11, 5, yel[4]); c.set(12, 5, org[4])
    c.hline(8, 12, 6, wood[3])  # duster contact shadow

    # --- Narrow Double Vertical Steel Locker Doors w/ Louvers & Handles (x=1..14, y=9..26) ---
    c.hline(1, 14, 9, edge_dk)
    c.hline(2, 13, 9, stl[1])   # crisp overhang shadow under top collar

    for y in range(10, 26):
        c.set(1, y, edge_dk)
        c.set(14, y, edge_dk)
        # Left door (x=2..7)
        c.set(2, y, cw[5] if y < 19 else cw[4])   # sunlit left door stile
        for x in range(3, 7):
            c.set(x, y, cw[4] if y < 18 else ibu[6])
        c.set(7, y, stl[1])                       # crisp center vertical door seam!
        # Right door (x=8..13)
        c.set(8, y, cw[5] if y < 17 else cw[4])   # catch-light on right door edge
        for x in range(9, 13):
            c.set(x, y, ibu[6] if y < 18 else ibu[5])
        c.set(13, y, stl[3])                      # shaded right frame stile

    # Upper Stamped Ventilation Louvers on BOTH doors (3 slits at y=11, 13, 15)
    for ly in (11, 13, 15):
        c.hline(3, 6, ly, stl[1])
        c.hline(3, 6, ly + 1, wht[6])
        c.hline(9, 12, ly, stl[1])
        c.hline(9, 12, ly + 1, cw[5])

    # Tiny white classroom label tag ("청소함") on upper-mid left door (x=3..5, y=17)
    c.set(3, 17, red[4]); c.set(4, 17, wht[6]); c.set(5, 17, wht[6])

    # Brushed-Metal Recessed Vertical Handles flanking center seam (x=6 & x=9, y=18..20)
    c.set(6, 18, wht[6]); c.set(6, 19, stl[6]); c.set(6, 20, stl[2])
    c.set(9, 18, wht[6]); c.set(9, 19, stl[5]); c.set(9, 20, stl[2])

    # Lower Stamped Ventilation Louvers on BOTH doors (2 slits at y=22, 24)
    for ly in (22, 24):
        c.hline(3, 6, ly, stl[1])
        c.hline(3, 6, ly + 1, cw[5])
        c.hline(9, 12, ly, stl[1])
        c.hline(9, 12, ly + 1, ibu[6])

    # --- Slightly Recessed Dark-Steel Kickplate & Base (y=26..29) ---
    c.set(1, 26, edge_dk); c.hline(2, 13, 26, stl[2]); c.set(14, 26, edge_dk)
    # Kickplate stepped inward 1px (x=2..13, y=27..28) w/ deep overhang shadow
    c.set(2, 27, edge_dk); c.hline(3, 12, 27, kur[1]); c.set(13, 27, edge_dk)
    c.set(2, 28, edge_dk); c.hline(3, 8, 28, stl[2]); c.hline(9, 12, 28, kur[2]); c.set(13, 28, edge_dk)
    c.hline(2, 13, 29, edge_dk)

    # --- Grounded Floor Contact Shadow (y=28..30 + right cast x=14..15) ---
    c.shadow(14, 27, core=False); c.shadow(14, 28, core=True); c.shadow(14, 29, core=True); c.shadow(15, 28, core=False)
    for x in range(3, 14):
        c.shadow(x, 30, core=(4 <= x <= 12))

    return c.save("mc-ogv2-in-r10-school-cleaning-locker.png")


# =============================================================================
# 6. mc-ogv2-in-r11-svc-dryer-stack.png (32x48, 2x3)
# Commercial coin-laundromat 3/4 double-wide stacked stainless & white dryer bank
# =============================================================================
def gen_svc_dryer_stack() -> Path:
    c = Canvas(32, 48)
    stl, cw, wht, kur = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    gls, nav, grn, yel, org, red, pnk, crm, teal, blu = (
        R["glass"], R["navy"], R["green"], R["yellow"], R["orange"],
        R["red"], R["pink"], R["cream"], R["teal"], R["blue"],
    )

    edge_dk = stl[0]  # #1c1c2c brushed dark gunmetal contour (zero #000000)

    # --- Deep 3/4 Brushed Stainless-Steel Roof Top + Twin Exhaust Duct Collars (y=1..10) ---
    c.hline(2, 29, 2, edge_dk)
    for y in range(3, 9):
        c.set(1, y, edge_dk)
        c.set(30, y, edge_dk)
        for x in range(2, 30):
            if x in (15, 16):
                # Central unit seam rib across 3/4 metallic roof
                col = stl[2] if x == 15 else stl[6]
            elif y == 3:
                col = stl[6] if x < 18 else stl[5]
            elif y == 8:
                col = wht[6] if x < 18 else stl[6]  # bright front roof catch-light
            elif (x + y * 2) in (18, 19, 34, 35):
                col = cw[5]                         # diagonal brushed-steel sheen
            else:
                col = stl[5] if x < 17 else stl[4]
            c.set(x, y, col)

    # Twin Cylindrical Exhaust Duct Collars on Metallic Roof (Left x=5..11, Right x=20..26, y=1..6)
    for dx0 in (5, 20):
        # Elliptical 3/4 collar mouth (y=1..3)
        c.hline(dx0 + 1, dx0 + 5, 1, edge_dk)
        c.set(dx0, 2, stl[1]); c.set(dx0 + 1, 2, wht[6])
        c.hline(dx0 + 2, dx0 + 4, 2, kur[1])        # dark exhaust throat interior
        c.set(dx0 + 3, 2, stl[3])                   # internal damper vane glint
        c.set(dx0 + 5, 2, stl[5]); c.set(dx0 + 6, 2, stl[1])

        c.set(dx0, 3, stl[1]); c.set(dx0 + 1, 3, stl[6])
        c.hline(dx0 + 2, dx0 + 4, 3, kur[2])
        c.set(dx0 + 5, 3, stl[4]); c.set(dx0 + 6, 3, stl[1])

        # Vertical galvanized collar wall (y=4..5) + roof contact shadow (y=6)
        c.set(dx0, 4, stl[2]); c.set(dx0 + 1, 4, wht[6]); c.hline(dx0 + 2, dx0 + 4, 4, stl[5]); c.set(dx0 + 5, 4, stl[3]); c.set(dx0 + 6, 4, stl[2])
        c.hline(dx0 + 1, dx0 + 5, 5, stl[3])
        c.hline(dx0 + 1, dx0 + 6, 6, stl[2])

    # Overhanging Brushed-Stainless Front Roof Fascia & Under-Lip Shadow (y=9..10)
    c.set(1, 9, edge_dk); c.set(30, 9, edge_dk)
    c.hline(2, 15, 9, stl[6]); c.hline(16, 29, 9, stl[5])
    c.hline(1, 30, 10, edge_dk)

    # --- Full Cabinet Vertical Frame & Center Column Mullion (y=11..45) ---
    for y in range(11, 45):
        c.set(1, y, edge_dk)
        c.set(30, y, edge_dk)
        # Left dryer bay background (x=2..14) & Right dryer bay background (x=17..29)
        for x in range(2, 15):
            c.set(x, y, wht[6] if x == 2 else (wht[5] if x < 11 else cw[5]))
        c.set(15, y, stl[2])  # center unit seam shadow
        c.set(16, y, stl[5])  # center unit seam highlight
        for x in range(17, 30):
            c.set(x, y, wht[5] if x == 17 else (cw[5] if x < 26 else cw[4]))

    # Brushed-stainless upper header bar w/ blue unit badges (y=11..12)
    c.hline(2, 14, 11, stl[5]); c.hline(17, 29, 11, stl[4])
    c.set(3, 11, nav[3]); c.set(4, 11, wht[6])  # Unit #1 badge
    c.set(18, 11, nav[3]); c.set(19, 11, wht[6])  # Unit #2 badge
    c.hline(2, 14, 12, cw[3]); c.hline(17, 29, 12, cw[3])

    # Helper to paint a crisp 11x11 commercial circular brushed-chrome tumbler door + warm laundry
    def paint_tumbler_door(
        cx: int,
        cy: int,
        cloth_a: tuple[int, int, int, int],
        cloth_b: tuple[int, int, int, int],
        cloth_c: tuple[int, int, int, int],
    ) -> None:
        for dy in range(cy - 5, cy + 6):
            for dx in range(cx - 5, cx + 6):
                dist2 = (dx - cx) ** 2 + (dy - cy) ** 2
                if dist2 > 27:
                    continue
                elif dist2 >= 16:
                    # Commercial brushed-chrome circular bezel
                    if dist2 >= 23:
                        c.set(dx, dy, stl[1] if dy >= cy else stl[2])
                    else:
                        c.set(dx, dy, wht[6] if (dx + dy < cx + cy - 1) else (stl[5] if dx <= cx else stl[3]))
                else:
                    # Dark perforated stainless drum + warm tumbled laundry swirl + glass glint
                    if (dx, dy) in ((cx - 2, cy - 2), (cx - 1, cy - 3), (cx - 3, cy - 1)):
                        c.set(dx, dy, wht[6])
                    elif (dx, dy) in ((cx - 1, cy - 2), (cx - 2, cy - 1)):
                        c.set(dx, dy, gls[6])
                    elif dy < cy:
                        # Perforated dark drum upper half
                        c.set(dx, dy, stl[2] if (dx + dy) % 2 == 0 else kur[0])
                    elif dy == cy:
                        # Tumbling laundry crest
                        if dx < cx - 1:
                            c.set(dx, dy, cloth_a)
                        elif dx <= cx + 1:
                            c.set(dx, dy, cloth_b)
                        else:
                            c.set(dx, dy, kur[1])
                    elif dy == cy + 1:
                        c.set(dx, dy, cloth_b if (dx - cx) % 2 == 0 else cloth_c)
                    else:
                        c.set(dx, dy, cloth_c if dx <= cx else cloth_a)

        # Heavy left hinge lugs & right dark commercial pull handle
        c.set(cx - 5, cy - 2, stl[3]); c.set(cx - 5, cy + 2, stl[3])
        c.set(cx + 5, cy - 1, kur[1]); c.set(cx + 5, cy, stl[6]); c.set(cx + 5, cy + 1, kur[1])

    # Upper Row Stacked Tumbler Doors (centers at (8, 18) and (23, 18))
    paint_tumbler_door(8,  18, org[5], crm[6], yel[4])   # warm coral, cream & sunny-gold clothes
    paint_tumbler_door(23, 18, blu[5], pnk[5], wht[6])   # sky-blue, pastel-rose & white towels

    # --- Central Commercial Coin-Slot & LED Control Console Belt (y=25..30) ---
    c.hline(2, 29, 25, stl[6])
    c.rect(2, 26, 29, 29, stl[2])
    c.vline(15, 25, 30, edge_dk); c.vline(16, 25, 30, stl[5])
    c.hline(2, 29, 30, edge_dk)

    for bx in (2, 17):
        # Brushed steel panel inset (bx..bx+12, y=26..29)
        c.rect(bx + 1, 26, bx + 11, 29, stl[3])
        # Dark LED timer readout w/ green & amber status LEDs (bx+1..bx+5, y=27..28)
        c.rect(bx + 1, 27, bx + 5, 28, kur[0])
        c.set(bx + 2, 27, grn[5]); c.set(bx + 3, 27, grn[4])          # active green cycle LED
        c.set(bx + 5, 27, yel[5]); c.set(bx + 2, 28, org[4])          # warm amber heat LED
        # Heat temp pushbuttons (bx+7..bx+8)
        c.set(bx + 7, 27, red[4]); c.set(bx + 8, 27, blu[5])
        c.set(bx + 7, 28, yel[5]); c.set(bx + 8, 28, wht[6])
        # Vertical chrome coin-slot & coin-return bezel on right (bx+10..bx+11, y=26..29)
        c.rect(bx + 10, 26, bx + 11, 29, stl[5])
        c.set(bx + 10, 26, wht[6])
        c.set(bx + 10, 27, kur[0])                                    # coin drop slit
        c.set(bx + 10, 28, yel[4])                                    # brass coin return button

    # Lower Row Stacked Tumbler Doors (centers at (8, 36) and (23, 36))
    paint_tumbler_door(8,  36, red[4], crm[6], pnk[4])   # crimson, ivory & blush laundry
    paint_tumbler_door(23, 36, yel[5], teal[5], org[4])  # golden, mint-aqua & peach laundry

    # --- Stainless-Steel Lint-Trap Kickplate & Grounded Base Plinth (y=43..45) ---
    c.hline(2, 29, 43, stl[5])
    c.rect(2, 44, 29, 44, stl[3])
    c.set(15, 43, stl[2]); c.set(15, 44, edge_dk)
    # Stamped intake louver slots along lower stainless kickplate
    for vx in (4, 6, 8, 10, 12, 19, 21, 23, 25, 27):
        c.set(vx, 44, stl[1])
    c.hline(1, 30, 45, edge_dk)

    # --- Grounded Floor Contact Shadow (y=46..47 + right cast x=30..31) ---
    for x in range(2, 31):
        c.shadow(x, 46, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 47, core=False)
    for y in range(34, 46):
        c.shadow(30, y, core=(y >= 40))
        if y >= 41:
            c.shadow(31, y, core=False)

    return c.save("mc-ogv2-in-r11-svc-dryer-stack.png")


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    gens = [
        gen_dept_eyewear_tower,
        gen_dept_gift_wrap,
        gen_dept_nail_bar,
        gen_home_washing_machine,
        gen_school_cleaning_locker,
        gen_svc_dryer_stack,
    ]
    for fn in gens:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
