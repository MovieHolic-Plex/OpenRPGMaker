#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for c52_jp_office_post + c44 QA redraws.

Generates 9 jp_city office, post-office & karaoke interior 3/4 top-down sprites:
  1. jp-ogv2-in-of-cabinet.png       (16x48, 1x3) - Tall pale-grey steel sliding-door cabinet w/ binders & archive box
  2. jp-ogv2-in-of-desk-chair-e.png  (16x32, 1x2) - Ergonomic mesh swivel chair facing east (right)
  3. jp-ogv2-in-of-server-rack.png   (16x48, 1x3) - Dark-slate IT server rack w/ top cable conduit & blade LEDs
  4. jp-ogv2-in-po-atm.png           (16x32, 1x2) - Japan Post Bank (ゆうちょ) emerald & cream ATM kiosk
  5. jp-ogv2-in-po-po-box.png        (32x32, 2x2) - Post-office brushed-steel & brass P.O. box locker wall
  6. jp-ogv2-in-po-sorting-shelf.png (32x32, 2x2) - Mail sorting 3x3 pigeonhole cubby shelf w/ red tray & mail
  7. jp-ogv2-in-kr-manga-shelf.png   (32x32, 2x2) - Dark-walnut lounge manga bookcase w/ packed tankobon spines
  8. jp-ogv2-in-kr-rental-shelf.png  (32x32, 2x2) - Karaoke box rental prop shelf w/ mics, tambourines, maracas & hats
  9. jp-ogv2-in-kr-speaker.png       (16x32, 1x2) - Dark-wood & charcoal hi-fi speaker tower w/ twin woofers & blue LED

Plus 2 adversarial QA bicycle redraws written directly to c44_jp_vehs2/pieces/:
  10. jp-ogv2-in-pb-bicycle.png      (16x32, 1x2) - Compact lower-half 3/4 mamachari bicycle (y=12..30, y=0..11 clear)
  11. jp-ogv2-in-mc-bike-rack.png    (16x32, 1x2) - Compact galvanized steel wheel-rack + sky-blue/white bicycle (y=11..30)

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
C44_PIECES_DIR = REPO_ROOT / "tiledata" / "ogv2-audit-remakes" / "c44_jp_vehs2" / "pieces"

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
        """Paint opaque 2-tone ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["kuro"][0] if core else R["pavement"][0]

    def save(self, filename: str, out_dir: Path = OUT_DIR) -> Path:
        os.makedirs(out_dir, exist_ok=True)
        out = out_dir / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-of-cabinet.png (16x48, 1x3)
# Tall Japanese office pale-grey steel sliding-door document cabinet w/ binders
# =============================================================================
def gen_of_cabinet() -> Path:
    c = Canvas(16, 48)
    cw, wht, ibu, stl, kuro = R["coolwhite"], R["white"], R["ibushi"], R["steel"], R["kuro"]
    gls, blu, nav, grn, red, yel, org, tel = (
        R["glass"], R["blue"], R["navy"], R["green"], R["red"], R["yellow"], R["orange"], R["teal"]
    )
    ced, dw, crm = R["cedar"], R["darkwood"], R["cream"]

    # --- Sunlit Pale-Grey Steel 3/4 Top Roof Plane (x=1..13, y=4..11 -> 8px roof slab) ---
    c.hline(2, 12, 4, stl[1])
    c.vline(1, 5, 44, stl[1])
    c.vline(13, 5, 44, kuro[0])

    for y in range(5, 10):
        for x in range(2, 13):
            if y == 5:
                col = wht[6] if x < 9 else cw[5]
            elif x == 2:
                col = wht[6]
            elif x == 12:
                col = ibu[5]
            elif (x + y) in (10, 11):
                col = cw[5]
            else:
                col = cw[4] if x < 9 else ibu[6]
            c.set(x, y, col)

    # Crisp sunlit front cornice bullnose lip (y=10) & overhang shadow (y=11)
    c.hline(2, 9, 10, wht[6])
    c.hline(10, 12, 10, cw[5])
    c.hline(2, 12, 11, stl[2])

    # --- Stacked Kokuyo-Style Archive Box Resting on Top Roof (x=4..11, y=1..6) ---
    c.hline(5, 12, 7, ibu[4])           # box contact shadow on steel roof
    c.vline(12, 4, 6, ibu[4])
    c.hline(5, 10, 1, ced[2])           # kraft lid rear contour
    c.vline(4, 2, 6, ced[2])
    c.vline(11, 2, 6, dw[2])
    # 3/4 White/Cream Lid on Archive Box (y=2..3)
    c.hline(5, 9, 2, wht[6]); c.set(10, 2, crm[6])
    c.hline(5, 9, 3, crm[6]); c.set(10, 3, crm[4])
    # Kraft Cardboard Front Face w/ Label & Finger Pull Hole (y=4..6)
    c.rect(5, 4, 10, 6, ced[5])
    c.vline(10, 4, 6, ced[3])
    c.set(6, 4, wht[6]); c.set(7, 4, wht[6]); c.set(8, 4, blu[4])  # index sticker
    c.set(7, 5, dw[1])                                             # finger hole
    c.hline(5, 10, 6, ced[4])

    # --- Outer Pale-Grey Steel Cabinet Frame Stiles (x=2, x=12, y=12..42) ---
    for y in range(12, 43):
        c.set(2, y, cw[5] if y < 29 else cw[4])
        c.set(12, y, ibu[5] if y < 29 else ibu[4])

    # --- Upper Sliding Glass Doors w/ Colorful King-Jim Ring Binders (y=12..27) ---
    c.hline(3, 11, 12, ibu[6])          # upper sliding track
    c.rect(3, 13, 6, 26, gls[1])        # left glass bay interior
    c.rect(8, 13, 11, 26, gls[0])       # right glass bay interior

    # Mid interior steel shelf (y=19..20)
    c.hline(3, 6, 19, cw[5]); c.hline(8, 11, 19, cw[4])
    c.hline(3, 6, 20, stl[2]); c.hline(8, 11, 20, stl[1])

    # Helper to draw a vertical 5px office ring-binder spine w/ King-Jim white label + pip
    def binder(bx: int, top_y: int, spine_hi: tuple[int, int, int, int], spine_dk: tuple[int, int, int, int], pip: tuple[int, int, int, int]) -> None:
        c.set(bx, top_y, spine_hi)
        c.set(bx, top_y + 1, wht[6])    # white spine title label
        c.set(bx, top_y + 2, pip)       # colored classification square
        c.set(bx, top_y + 3, spine_hi)
        c.set(bx, top_y + 4, spine_dk)  # finger pull ring / shaded base

    # Top shelf binders (y=14..18): Cobalt, Emerald, Crimson, Sky-Blue | Yellow, Teal + Paper Stack
    binder(3, 14, blu[4], blu[2], red[4])
    binder(4, 14, grn[4], grn[2], grn[5])
    binder(5, 14, red[4], red[2], yel[5])
    binder(6, 14, blu[5], blu[3], blu[4])
    binder(8, 14, yel[5], yel[3], org[4])
    binder(9, 14, tel[4], tel[2], tel[5])
    # Horizontal stacked A4 ream on top-right shelf (x=10..11, y=15..18)
    c.hline(10, 11, 15, blu[4])
    c.hline(10, 11, 16, wht[6])
    c.hline(10, 11, 17, cw[4])
    c.hline(10, 11, 18, wht[6])

    # Second shelf binders (y=21..25 + base y=26): Navy pair, Orange, White | Green, Blue, Red, Slate
    for bx, hi, dk, pip in (
        (3, nav[4], nav[2], blu[5]),
        (4, nav[3], nav[1], blu[4]),
        (5, org[4], org[2], yel[5]),
        (6, cw[5],  cw[3],  red[4]),
        (8, grn[4], grn[2], yel[5]),
        (9, blu[4], blu[2], gls[6]),
        (10, red[3], red[1], org[4]),
        (11, ibu[5], ibu[3], blu[4]),
    ):
        binder(bx, 21, hi, dk, pip)
        c.set(bx, 26, dk)

    # Overlapping Center Glass Door Frame Mullion (x=7) + Specular Glass Glints
    c.vline(7, 12, 27, cw[4])
    c.set(7, 12, wht[6]); c.set(7, 19, stl[6])  # sliding glass lock cylinder
    c.set(3, 13, wht[6]); c.set(4, 13, gls[6]); c.set(3, 15, gls[6])
    c.set(8, 13, gls[6]); c.set(9, 13, gls[5])
    c.hline(3, 11, 27, cw[4])                   # lower glass door rail

    # --- Mid Waist Ledge (y=28..29) ---
    c.hline(2, 9, 28, wht[6]); c.hline(10, 12, 28, cw[5])
    c.hline(2, 12, 29, stl[2])

    # --- Lower Solid Pale-Grey Steel Sliding Doors (y=30..42) ---
    # Left forward sliding panel (x=3..7) + step shadow (x=8) + right recessed panel (x=9..11)
    for y in range(30, 43):
        for x in range(3, 8):
            if y == 30:
                col = wht[6] if x < 7 else cw[5]
            elif y == 42:
                col = ibu[4]
            elif x == 3:
                col = cw[5]
            else:
                col = cw[4] if y < 37 else ibu[6]
            c.set(x, y, col)
        # Crisp step shadow cast by overlapping left sliding door onto right door
        c.set(8, y, stl[2] if y < 42 else stl[1])
        for x in range(9, 12):
            if y == 30:
                col = cw[4]
            elif y == 42:
                col = ibu[3]
            else:
                col = ibu[6] if y < 36 else ibu[5]
            c.set(x, y, col)

    # Recessed vertical oval steel finger-pulls & cylinder lock on lower doors
    c.vline(4, 35, 37, stl[2]); c.vline(5, 35, 37, wht[6])
    c.set(7, 35, stl[1])                        # center plunger lock
    c.vline(10, 35, 37, stl[2]); c.vline(11, 35, 37, cw[5])

    # --- Recessed Dark-Steel Plinth Base & Grounded Floor Shadow (y=43..47) ---
    c.hline(2, 12, 43, ibu[4])
    c.hline(2, 12, 44, stl[1])
    c.set(2, 44, stl[3]); c.set(11, 44, stl[2])
    c.hline(1, 13, 45, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 46, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 47, core=False)
    for y in range(37, 46):
        c.shadow(14, y, core=(y >= 41))
        if y >= 42:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-of-cabinet.png")


# =============================================================================
# 2. jp-ogv2-in-of-desk-chair-e.png (16x32, 1x2)
# Modern ergonomic Japanese office mesh swivel chair facing RIGHT (east)
# =============================================================================
def gen_of_desk_chair_e() -> Path:
    c = Canvas(16, 32)
    nav, kaw, stl, cw, wht, kuro = R["navy"], R["kawara"], R["steel"], R["coolwhite"], R["white"], R["kuro"]

    # --- Grounded Elliptical Floor Shadow Under 5-Star Caster Base (y=26..30) ---
    for x in range(3, 14):
        c.shadow(x, 27, core=(5 <= x <= 11))
        c.shadow(x, 28, core=(4 <= x <= 12))
        c.shadow(x, 29, core=(5 <= x <= 11))
    for x in range(5, 12):
        c.shadow(x, 30, core=False)
    c.shadow(2, 28, core=False); c.shadow(14, 28, core=False); c.shadow(14, 29, core=False)

    # --- Chrome 5-Star Spider Base & Dual-Wheel Casters (y=21..29) ---
    # Under-seat tilt control box & adjustment lever (x=6..11, y=20..21)
    c.rect(6, 20, 9, 21, kuro[1])
    c.set(10, 21, stl[3]); c.set(11, 21, kuro[2])   # height paddle lever

    # Central gleaming chrome pneumatic gas-lift column (x=7..8, y=22..25)
    for y in range(22, 26):
        c.set(7, y, wht[6] if y < 25 else stl[6])
        c.set(8, y, stl[4])

    # 5-Star Brushed-Chrome Legs radiating in 3/4 perspective (y=25..27)
    c.hline(6, 9, 25, stl[6]); c.set(7, 25, wht[6])  # central spider hub
    # Rear-NW & Rear-NE legs
    c.set(4, 25, stl[5]); c.set(5, 25, stl[5])
    c.set(10, 25, stl[4]); c.set(11, 25, stl[3])
    # Front-SW, Center-S, & Front-SE legs
    c.set(3, 26, stl[5]); c.set(4, 26, wht[6]); c.set(5, 26, stl[6])
    c.set(7, 26, wht[6]); c.set(8, 26, stl[5])
    c.set(10, 26, stl[5]); c.set(11, 26, stl[4]); c.set(12, 26, stl[3])

    # 5 Dual-wheel black/steel swivel casters
    for cx, cy in ((3, 26), (12, 26), (3, 27), (7, 27), (12, 27)):
        c.set(cx, cy, stl[3])
        c.set(cx, cy + 1, kuro[1])
        c.set(cx + 1, cy + 1, kuro[0])

    # --- Far (North) Dark T-Armrest (x=6..11, y=11..13) ---
    c.hline(6, 10, 11, stl[4]); c.set(7, 11, cw[4])  # sunlit top pad
    c.hline(6, 11, 12, kuro[1])
    c.set(8, 13, kuro[2])                            # far support stalk

    # --- 3/4 Contoured Navy Padded Seat Cushion Facing East (x=4..13, y=14..19) ---
    c.hline(5, 11, 14, nav[4]); c.hline(6, 9, 14, nav[5]); c.set(12, 14, nav[2])
    c.set(4, 15, kuro[2]); c.hline(5, 11, 15, nav[4]); c.hline(6, 9, 15, nav[5]); c.set(12, 15, nav[4]); c.set(13, 15, nav[1])
    c.set(4, 16, kuro[2]); c.hline(5, 11, 16, nav[3]); c.set(12, 16, nav[4]); c.set(13, 16, nav[2])
    # Waterfall front cushion lip on east edge (x=12..13) + side bolster (y=17..19)
    c.hline(5, 11, 17, nav[3]); c.set(12, 17, nav[3]); c.set(13, 17, nav[1])
    c.hline(5, 12, 18, nav[1]); c.set(13, 18, kuro[0])
    c.hline(5, 11, 19, kuro[1])

    # --- Curved Ergonomic Mesh Backrest on West Facing East (x=2..7, y=3..18) ---
    # 3/4 Curved Polymer Top Arch (y=3..5)
    c.hline(3, 5, 3, kuro[1])
    c.set(2, 4, kuro[1]); c.set(3, 4, cw[4]); c.set(4, 4, stl[5]); c.set(5, 4, stl[4]); c.set(6, 4, kuro[2])
    c.set(2, 5, kuro[0]); c.set(3, 5, stl[5]); c.set(4, 5, nav[4]); c.set(5, 5, nav[3]); c.set(6, 5, stl[3]); c.set(7, 5, kuro[1])

    # Concave Breathable Navy/Slate Mesh Face (x=4..6) + Sculpted Charcoal Spine & Lumbar Brace (x=2..3)
    for y in range(6, 15):
        c.set(2, y, kuro[0])
        # Lumbar support band across back spine at y=11..12
        if y in (11, 12):
            c.set(3, y, stl[5] if y == 11 else stl[3])
        else:
            c.set(3, y, kuro[4] if y < 10 else kuro[3])
        # Breathable navy mesh weave visible on east-facing inner curve
        for x in (4, 5):
            c.set(x, y, nav[3] if (x + y) % 2 == 0 else kaw[2])
        c.set(6, y, kuro[3] if y < 11 else kuro[2])

    # Lower curved J-spine bracket connecting backrest under seat pan (x=3..5, y=15..19)
    c.set(3, 15, kuro[0]); c.set(4, 15, stl[3])
    c.set(3, 16, kuro[0]); c.set(4, 16, stl[3])
    c.set(3, 17, kuro[1]); c.set(4, 17, kuro[3]); c.set(5, 17, kuro[2])
    c.set(4, 18, kuro[1]); c.set(5, 18, kuro[2])

    # --- Foreground (South) T-Armrest Overlapping Near Seat Edge (x=6..11, y=16..20) ---
    c.set(6, 16, stl[5]); c.hline(7, 9, 16, cw[4]); c.set(10, 16, stl[4]); c.set(11, 16, kuro[2])
    c.hline(6, 11, 17, kuro[1]); c.set(6, 17, kuro[2])
    c.set(8, 18, stl[3]); c.set(9, 18, kuro[1])      # upright foreground arm post
    c.set(8, 19, stl[2]); c.set(9, 19, kuro[0])

    return c.save("jp-ogv2-in-of-desk-chair-e.png")


# =============================================================================
# 3. jp-ogv2-in-of-server-rack.png (16x48, 1x3)
# Tall dark-slate IT server rack cabinet w/ top cable conduit & blade status LEDs
# =============================================================================
def gen_of_server_rack() -> Path:
    c = Canvas(16, 48)
    kuro, stl, kaw, cw, wht = R["kuro"], R["steel"], R["kawara"], R["coolwhite"], R["white"]
    gls, tel, grn, blu, org, yel = R["glass"], R["teal"], R["green"], R["blue"], R["orange"], R["yellow"]

    # --- 3/4 Perforated Dark-Slate Metallic Top Roof Slab (x=1..13, y=3..10 -> 8px roof) ---
    c.hline(2, 12, 3, kuro[0])
    c.vline(1, 4, 43, kuro[1])
    c.vline(13, 4, 43, kuro[0])

    for y in range(4, 9):
        for x in range(2, 13):
            if y == 4:
                col = stl[5] if x < 9 else stl[4]
            elif x == 2:
                col = stl[5]
            elif x == 12:
                col = kuro[3]
            elif 3 <= x <= 6 and 5 <= y <= 7:
                # Perforated top exhaust fan grille mesh
                col = kuro[1] if (x + y) % 2 == 0 else stl[3]
            else:
                col = kuro[5] if x < 8 else kuro[4]
            c.set(x, y, col)

    # Top Cable Conduit Collar & Patch Cable Bundle Arcing into Roof (x=7..11, y=1..6)
    c.rect(8, 4, 11, 6, kuro[2])        # raised brush-grommet cable collar
    c.hline(8, 11, 4, stl[5])
    c.hline(9, 10, 5, kuro[0])          # dark conduit throat
    # Bundled blue Cat6 & amber fiber-optic trunk cables curving into conduit (y=1..4)
    c.set(7, 1, blu[5]); c.set(8, 1, blu[4]); c.set(9, 1, org[4])
    c.set(8, 2, gls[6]); c.set(9, 2, blu[4]); c.set(10, 2, yel[5])
    c.set(9, 3, blu[4]); c.set(10, 3, org[4])

    # Crisp beveled metallic front cornice (y=9) & rack ID header bar (y=10)
    c.hline(2, 9, 9, stl[6]); c.set(3, 9, cw[5])
    c.hline(10, 12, 9, stl[4])
    c.hline(2, 12, 10, kuro[1])
    c.set(3, 10, gls[6]); c.set(4, 10, wht[6])  # lit rack ID tag "R-01"

    # --- Outer Dark-Slate Rack Pillars & 19-Inch EIA Rails (y=11..41) ---
    for y in range(11, 42):
        c.set(2, y, kuro[4] if y < 28 else kuro[3])
        c.set(12, y, kuro[2] if y < 28 else kuro[1])
        # Inner EIA mounting rails w/ cage-nut pips every 4px
        c.set(3, y, stl[4] if y % 4 == 1 else kuro[2])
        c.set(11, y, stl[3] if y % 4 == 1 else kuro[1])

    # Deep dark-slate interior cavity behind ventilated mesh/glass door (x=4..10, y=11..41)
    c.rect(4, 11, 10, 41, kuro[0])

    # Unit 1 (y=12..14): 1U Fiber/Ethernet Patch Switch w/ Cyan & Emerald Link LEDs
    c.hline(4, 10, 12, kuro[3])
    c.set(4, 13, grn[5]); c.set(5, 13, gls[6]); c.set(6, 13, grn[5]); c.set(7, 13, tel[5])
    c.set(8, 13, stl[4]); c.set(9, 13, gls[6]); c.set(10, 13, yel[5])
    c.hline(4, 10, 14, kuro[2])

    # Unit 2 (y=16..19): 2U Blade Server Chassis #1 (Vertical blades + Emerald/Cyan/Amber LEDs)
    c.rect(4, 16, 10, 19, kuro[2])
    c.hline(4, 10, 16, stl[3])
    for bx, led in ((4, grn[5]), (6, gls[6]), (8, grn[5]), (10, org[5])):
        c.set(bx, 17, led)
        c.set(bx, 18, stl[4])
    c.hline(4, 10, 19, kuro[1])

    # Unit 3 (y=21..24): 2U Compute Blade Server #2 w/ Mini Cyan LCD & Activity LEDs
    c.rect(4, 21, 10, 24, kuro[2])
    c.hline(4, 10, 21, kaw[3])
    c.set(4, 22, grn[5]); c.set(5, 22, grn[4]); c.set(6, 22, yel[5]); c.set(7, 22, grn[5])
    c.set(8, 22, gls[6]); c.set(9, 22, tel[4]); c.set(10, 22, gls[5])  # mini diagnostic LCD
    c.hline(4, 8, 23, kuro[3]); c.set(9, 23, kuro[1])
    c.hline(4, 10, 24, kuro[1])

    # Unit 4 (y=26..30): 3U Hot-Swap SAN Storage Array (Drive sleds + status pips)
    c.rect(4, 26, 10, 30, kuro[2])
    c.hline(4, 10, 26, stl[3])
    for dx, led in ((4, grn[5]), (6, grn[5]), (8, yel[5]), (10, tel[5])):
        c.set(dx, 27, led)
        c.set(dx, 28, stl[4])
        c.set(dx, 29, kuro[3])

    # Unit 5 (y=32..35): 2U Application Server w/ Blue Power Button & Emerald Array
    c.rect(4, 32, 10, 35, kuro[2])
    c.hline(4, 10, 32, kuro[4])
    c.set(4, 33, blu[5]); c.set(5, 33, gls[6]); c.set(7, 33, grn[5]); c.set(9, 33, grn[4])
    c.hline(4, 10, 34, kuro[3])

    # Unit 6 (y=37..40): Bottom Heavy Rackmount UPS Battery Unit w/ Charge Bar Graph
    c.rect(4, 37, 10, 40, kuro[3])
    c.hline(4, 10, 37, stl[4])
    c.set(5, 38, grn[5]); c.set(6, 38, grn[5]); c.set(7, 38, grn[4]); c.set(8, 38, gls[6]); c.set(9, 38, org[4])
    c.hline(4, 10, 39, kuro[2])

    # Smoked-glass / perforated mesh door reflection glints & swing lock handle
    c.set(4, 11, gls[5]); c.set(5, 11, stl[5]); c.set(4, 15, gls[4]); c.set(5, 20, gls[4])
    c.vline(11, 24, 27, stl[5]); c.set(11, 24, wht[6])  # swing-handle latch

    # --- Heavy-Duty Rack Frame Base, Swivel Casters & Floor Shadow (y=42..47) ---
    c.hline(2, 12, 42, stl[3]); c.set(2, 42, stl[5])
    c.hline(1, 13, 43, kuro[0])
    # Left & right heavy rack casters (y=44..45) + dark under-chassis clearance
    c.set(2, 44, stl[5]); c.set(3, 44, stl[3]); c.set(2, 45, kuro[1]); c.set(3, 45, kuro[0])
    c.hline(4, 9, 44, kuro[0])
    c.set(10, 44, stl[4]); c.set(11, 44, stl[2]); c.set(10, 45, kuro[1]); c.set(11, 45, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 45, core=(3 <= x <= 13))
        c.shadow(x, 46, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 47, core=False)
    for y in range(37, 45):
        c.shadow(14, y, core=(y >= 41))
        if y >= 42:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-of-server-rack.png")


# =============================================================================
# 4. jp-ogv2-in-po-atm.png (16x32, 1x2)
# Japan Post Bank (ゆうちょ銀行) emerald-green & cream ATM kiosk in 3/4 top-down
# =============================================================================
def gen_po_atm() -> Path:
    c = Canvas(16, 32)
    grn, mid, crm, wht, cw = R["green"], R["midori"], R["cream"], R["white"], R["coolwhite"]
    gls, tel, yel, stl, kuro = R["glass"], R["teal"], R["yellow"], R["steel"], R["kuro"]

    # --- 3/4 Cream Canopy Roof w/ Emerald-Green Trim Stripes (x=1..13, y=2..9 -> 7px top) ---
    c.hline(2, 12, 2, grn[0])
    c.vline(1, 3, 28, grn[1])
    c.vline(13, 3, 28, kuro[0])

    for y in range(3, 7):
        c.set(2, y, grn[5] if y <= 4 else grn[4])   # emerald left roof trim stripe
        c.set(11, y, grn[4])                        # emerald right roof trim stripe
        c.set(12, y, grn[3])
        for x in range(3, 11):
            if y == 3:
                col = wht[6] if x < 9 else crm[6]
            else:
                col = crm[6] if (x + y < 11) else crm[5]
            c.set(x, y, col)

    # Crisp sunlit cream canopy lip (y=7) + Iconic Japan Post Bank Emerald Header (y=8..9)
    c.set(2, 7, grn[5]); c.hline(3, 9, 7, wht[6]); c.set(10, 7, crm[6]); c.set(11, 7, grn[4]); c.set(12, 7, grn[3])
    c.hline(2, 10, 8, grn[4]); c.hline(11, 12, 8, grn[3])
    c.set(3, 8, wht[6]); c.set(4, 8, grn[5])        # JP Bank white/mint emblem pip
    c.hline(6, 9, 8, crm[6])                        # "ゆうちょ" white signage lettering bar
    c.hline(2, 10, 9, grn[3]); c.hline(11, 12, 9, grn[2])

    # --- Privacy Side Cheeks & Recessed Angled Glowing Screen Alcove (y=10..19) ---
    for y in range(10, 28):
        c.set(2, y, crm[6] if y < 20 else crm[5])   # warm cream left cheek
        c.set(12, y, grn[2] if y < 20 else mid[2])  # 3/4 shaded green right cheek
    for y in range(10, 16):
        c.set(11, y, crm[4])

    c.hline(3, 10, 10, kuro[1])                     # deep canopy hood shadow
    c.vline(3, 11, 15, stl[2]); c.vline(10, 11, 15, stl[2])

    # Angled Glowing Customer Touchscreen (x=4..9, y=11..15)
    c.hline(4, 9, 11, grn[4]); c.set(5, 11, wht[6]); c.set(6, 11, wht[6])  # green JP UI header
    c.rect(4, 12, 9, 14, gls[6])
    c.set(4, 12, wht[6])                            # screen glare highlight
    c.set(5, 13, grn[5]); c.set(6, 13, grn[4])      # green withdrawal touch button
    c.set(8, 13, yel[5])                            # yellow transfer button
    c.hline(4, 9, 14, tel[5])
    c.hline(4, 9, 15, stl[3])                       # lower screen bezel
    c.set(10, 12, stl[6])                           # customer rear-view safety mirror pip

    # --- Protruding 3/4 Keypad, IC-Card & Passbook (通帳) Counter Shelf (y=16..19) ---
    c.hline(2, 11, 16, wht[6])
    # Left receipt slit (x=3), Center PIN pad (x=4..6), Right glowing Card & Passbook slots (x=8..10)
    c.set(3, 17, kuro[1])                           # receipt slot
    c.rect(4, 17, 6, 18, stl[4])                    # recessed metal PIN keypad
    c.set(4, 17, cw[5]); c.set(5, 17, cw[5]); c.set(6, 18, grn[5])
    c.set(7, 17, crm[5]); c.set(7, 18, crm[5])
    # Passbook slot (x=8..10, y=17) + glowing green IC card reader (x=9..10, y=18)
    c.hline(8, 10, 17, kuro[0]); c.set(8, 16, grn[5]); c.set(9, 16, grn[5])
    c.set(8, 18, crm[5]); c.set(9, 18, grn[5]); c.set(10, 18, kuro[1])

    # Crisp overhanging counter bullnose lip (y=19) + under-shelf shadow (y=20)
    c.hline(2, 9, 19, wht[6]); c.hline(10, 11, 19, crm[5])
    c.hline(3, 11, 20, crm[1])

    # --- Lower Cream Kiosk Body w/ Cash Bill Shutter & Green Accent Band (y=21..28) ---
    for y in range(21, 28):
        for x in range(3, 12):
            c.set(x, y, crm[6] if x < 7 else (crm[5] if x < 10 else crm[4]))

    # Recessed Cash Dispenser Shutter (x=4..8, y=21..23)
    c.rect(4, 21, 8, 23, stl[2])
    c.hline(5, 7, 22, stl[5]); c.set(8, 21, yel[5])  # brushed cash shutter + indicator pip

    # Signature lower Japan Post emerald-green stripe (y=25..26)
    c.hline(2, 9, 25, grn[4]); c.hline(10, 11, 25, grn[3])
    c.hline(2, 9, 26, grn[3]); c.hline(10, 11, 26, grn[2])

    # Recessed dark-steel base plinth & floor shadow (y=28..31)
    c.hline(2, 12, 28, stl[1]); c.set(2, 28, stl[3])
    c.hline(1, 13, 29, kuro[0])

    for x in range(2, 15):
        c.shadow(x, 30, core=(3 <= x <= 13))
    for x in range(3, 14):
        c.shadow(x, 31, core=False)
    for y in range(22, 30):
        c.shadow(14, y, core=(y >= 25))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-po-atm.png")


# =============================================================================
# 5. jp-ogv2-in-po-po-box.png (32x32, 2x2)
# Japanese post-office brushed-steel & brass P.O. box locker wall in 3/4 top-down
# =============================================================================
def gen_po_box() -> Path:
    c = Canvas(32, 32)
    stl, cw, wht, ibu, kuro = R["steel"], R["coolwhite"], R["white"], R["ibushi"], R["kuro"]
    yel, org, red, crm, pnk = R["yellow"], R["orange"], R["red"], R["cream"], R["pink"]

    # --- Sunlit Brushed-Steel 3/4 Cabinet Top Ledge (x=1..29, y=2..9 -> 7px top) ---
    c.hline(2, 28, 2, stl[1])
    c.vline(1, 3, 28, stl[1])
    c.vline(29, 3, 28, kuro[0])

    for y in range(3, 7):
        for x in range(2, 29):
            if x == 15:
                col = stl[3]                        # subtle modular bank seam on top
            elif x == 16:
                col = wht[6]
            elif y == 3:
                col = wht[6] if x < 20 else cw[5]
            elif x == 2:
                col = wht[6]
            elif x >= 27:
                col = stl[4]
            elif (x + y * 2) in (14, 15, 28, 29):
                col = cw[5]                         # diagonal brushed-steel sheen
            else:
                col = stl[6] if x < 19 else stl[5]
            c.set(x, y, col)

    # Small crimson-trimmed postal directory card resting flat on top-left (x=5..10, y=4..5)
    c.hline(5, 10, 4, red[4])
    c.hline(5, 10, 5, wht[6]); c.set(10, 5, crm[5])
    c.hline(6, 11, 6, stl[3])

    # Crisp sunlit front steel cornice lip (y=7) + Crimson Post-Office Header Stripe (y=8..9)
    c.hline(2, 19, 7, wht[6]); c.hline(20, 28, 7, stl[6])
    c.hline(2, 20, 8, red[4]); c.hline(21, 28, 8, red[3])
    # Tiny crisp white postal "〒" / zone plate accents on crimson stripe
    c.set(4, 8, wht[6]); c.set(5, 8, wht[6]); c.set(7, 8, crm[6])
    c.hline(2, 28, 9, kuro[1])                      # overhang shadow above locker grid

    # --- Outer Brushed-Steel Frame Stiles & 5x3 Recessed Brass-Dial P.O. Box Grid (y=10..24) ---
    for y in range(10, 26):
        c.set(2, y, cw[5] if y < 19 else stl[6])
        c.set(27, y, stl[4] if y < 19 else stl[3])
        c.set(28, y, stl[2])

    # Fill dark recessed grid seams across x=3..26, y=10..24
    c.rect(3, 10, 26, 24, stl[1])

    # 5 columns (x=3..6, 8..11, 13..16, 18..21, 23..26) x 3 rows (y=10..13, 15..18, 20..23)
    col_starts = (3, 8, 13, 18, 23)
    row_starts = (10, 15, 20)
    has_mail = {(0, 0), (2, 0), (4, 1), (1, 1), (3, 2)}

    for r_idx, by in enumerate(row_starts):
        for c_idx, bx in enumerate(col_starts):
            is_left = (c_idx < 3)
            # Row 0: sunlit top door bevel + white/cream box number tag
            c.hline(bx, bx + 3, by, cw[5] if is_left else stl[6])
            c.set(bx, by, wht[6] if (c_idx + r_idx) % 2 == 0 else crm[6])

            # Row 1: brushed-steel door + recessed inspection slot (some peeking mail!)
            c.set(bx, by + 1, stl[6] if is_left else stl[5])
            if (c_idx, r_idx) in has_mail:
                c.set(bx + 1, by + 1, wht[6] if c_idx != 2 else pnk[5])
                c.set(bx + 2, by + 1, crm[5] if c_idx != 2 else wht[6])
            else:
                c.set(bx + 1, by + 1, kuro[1])
                c.set(bx + 2, by + 1, kuro[1])
            c.set(bx + 3, by + 1, stl[4])

            # Row 2: brushed-steel door + gleaming brass combination lock dial & keyhole
            c.set(bx, by + 2, cw[4] if is_left else stl[5])
            c.set(bx + 1, by + 2, ibu[5] if is_left else stl[4])
            c.set(bx + 2, by + 2, yel[5])           # bright brass dial highlight!
            c.set(bx + 3, by + 2, org[3])           # shaded brass bezel

            # Row 3: recessed bottom door bevel
            c.hline(bx, bx + 3, by + 3, ibu[4] if is_left else stl[3])

    # --- Lower Crimson Trim Line, Recessed Steel Plinth & Floor Shadow (y=25..31) ---
    c.hline(2, 20, 25, red[3]); c.hline(21, 28, 25, red[2])
    c.hline(2, 28, 26, stl[2]); c.set(2, 26, stl[4])
    c.hline(2, 28, 27, kuro[1])
    c.hline(1, 29, 28, kuro[0])

    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-po-po-box.png")


# =============================================================================
# 6. jp-ogv2-in-po-sorting-shelf.png (32x32, 2x2)
# Post-office mail sorting cubby shelf w/ top red postal tray & 3x3 mail slots
# =============================================================================
def gen_po_sorting_shelf() -> Path:
    c = Canvas(32, 32)
    ced, wood, dw, stl, kuro = R["cedar"], R["wood"], R["darkwood"], R["steel"], R["kuro"]
    wht, cw, crm, red, blu, yel, grn, pnk, gls = (
        R["white"], R["coolwhite"], R["cream"], R["red"], R["blue"],
        R["yellow"], R["green"], R["pink"], R["glass"],
    )

    # --- Warm-Wood & Steel 3/4 Top Shelf (x=1..29, y=3..9 -> 7px top depth) ---
    c.hline(2, 28, 3, dw[0])
    c.vline(1, 4, 28, dw[0])
    c.vline(29, 4, 28, kuro[0])

    for y in range(4, 8):
        for x in range(2, 29):
            if x in (2, 28) and y in (4, 7):
                col = stl[5] if x == 2 else stl[4]  # steel corner reinforcement brackets
            elif y == 4:
                col = ced[6] if x < 20 else ced[5]
            elif x == 2:
                col = ced[6]
            elif x >= 27:
                col = wood[4]
            else:
                col = ced[5] if x < 18 else wood[6]
            c.set(x, y, col)

    # Crisp sunlit wooden front bullnose lip (y=8) + overhang shadow (y=9)
    c.hline(2, 19, 8, ced[6]); c.hline(20, 28, 8, ced[5])
    c.set(2, 8, stl[6]); c.set(28, 8, stl[4])
    c.hline(2, 28, 9, dw[0])

    # --- Top Prop 1: Iconic Red Japan Post Plastic Sorting Tray w/ Mail (x=4..14, y=1..6) ---
    c.hline(5, 15, 7, wood[3])                      # tray contact shadow on wooden top
    c.vline(15, 3, 6, wood[3])
    c.hline(5, 13, 1, red[2])                       # rear rim of red tub
    c.vline(4, 2, 6, red[2]); c.vline(14, 2, 6, red[1])
    c.rect(5, 2, 13, 4, red[1])                     # tub interior
    # Fanned white & airmail letters inside red postal tray (x=6..12, y=2..4)
    c.hline(6, 9, 2, wht[6]); c.set(10, 2, red[4]); c.set(11, 2, blu[4]); c.set(12, 2, crm[6])
    c.hline(6, 12, 3, wht[6]); c.set(8, 3, cw[4]); c.set(11, 3, crm[5])
    # Front wall & sunlit rim of red postal tray (y=4..6)
    c.hline(4, 13, 4, red[5]); c.set(14, 4, red[4])
    c.hline(5, 11, 5, red[4]); c.hline(12, 13, 5, red[3])
    c.set(8, 5, wht[6]); c.set(9, 5, wht[6])        # white routing label on tray front
    c.hline(5, 13, 6, red[2])

    # --- Top Prop 2: String-Tied Kraft Parcel Bundle on Right (x=19..25, y=3..6) ---
    c.hline(20, 26, 7, wood[3])
    c.rect(19, 3, 25, 4, ced[5]); c.hline(19, 24, 3, ced[6])
    c.rect(19, 5, 25, 6, wood[4])
    c.vline(22, 3, 6, wht[6]); c.hline(19, 25, 4, wht[6])  # white parcel twine cross
    c.set(20, 4, red[4])                                   # red "速達" express sticker

    # --- 3x3 Pigeonhole Sorting Cubbies Overflowing w/ Envelopes & Parcels (y=10..25) ---
    for y in range(10, 26):
        c.set(2, y, ced[6] if y < 19 else ced[5])
        c.set(27, y, wood[5] if y < 19 else wood[4])
        c.set(28, y, stl[2])                        # steel side frame backing

    # Deep recessed cubby interior background (x=3..26, y=10..24)
    c.rect(3, 10, 26, 24, dw[0])

    # Vertical wooden cubby dividers at x=10..11 and x=19..20
    for dx in (10, 19):
        c.vline(dx, 10, 24, dw[2])
        c.vline(dx + 1, 10, 24, ced[5])

    # Horizontal cubby shelves at y=14, y=19, and bottom sorting ledge y=25
    for sy in (14, 19, 25):
        c.hline(3, 18, sy, ced[5])
        c.hline(19, 26, sy, wood[6])
        # Postal district index tags clipped along shelf edges!
        c.set(5, sy, grn[4]); c.set(6, sy, wht[6])
        c.set(14, sy, red[4]); c.set(15, sy, wht[6])
        c.set(22, sy, blu[4]); c.set(23, sy, wht[6])

    # Populate each of the 9 pigeonholes (cols: 3..9, 12..18, 21..26; rows: 10..13, 15..18, 20..24)
    # Row 1, Col 1 (x=3..9, y=10..13): Neat stack of white letters + red stamp
    c.hline(4, 8, 11, cw[4])
    c.hline(3, 8, 12, wht[6]); c.set(8, 12, red[4])
    c.hline(3, 9, 13, crm[6]); c.set(6, 13, cw[4])

    # Row 1, Col 2 (x=12..18, y=10..13): Upright leaning airmail & sky-blue express envelopes
    c.vline(12, 11, 13, wht[6]); c.vline(13, 10, 13, gls[6]); c.vline(14, 11, 13, blu[4])
    c.hline(15, 18, 12, wht[6]); c.hline(15, 18, 13, crm[5]); c.set(17, 12, red[4])

    # Row 1, Col 3 (x=21..26, y=10..13): Padded kraft jiffy packets w/ white address label
    c.rect(21, 11, 25, 13, ced[5]); c.hline(21, 25, 11, ced[6])
    c.set(22, 12, wht[6]); c.set(23, 12, wht[6]); c.vline(26, 12, 13, wood[4])

    # Row 2, Col 1 (x=3..9, y=15..18): Fanned postcards (white, cream, pink notice)
    c.set(4, 16, wht[6]); c.set(5, 16, pnk[5]); c.set(7, 16, crm[6]); c.set(8, 16, wht[6])
    c.hline(3, 9, 17, wht[6]); c.set(6, 17, pnk[4])
    c.hline(4, 9, 18, cw[4]); c.set(4, 18, wht[6])

    # Row 2, Col 2 (x=12..18, y=15..18): Thick banded letter bundle (yellow strap)
    c.rect(13, 16, 17, 18, wht[6])
    c.hline(13, 17, 17, cw[4])
    c.vline(15, 16, 18, yel[5])                     # yellow postal rubber band!
    c.set(12, 18, crm[6]); c.set(18, 18, cw[3])

    # Row 2, Col 3 (x=21..26, y=15..18): Stacked business envelopes + blue registration slip
    c.hline(22, 26, 16, blu[5])
    c.hline(21, 26, 17, wht[6])
    c.hline(21, 25, 18, crm[6]); c.set(26, 18, cw[3])

    # Row 3, Col 1 (x=3..9, y=20..24): Small brown parcel box + white shipping barcode label
    c.rect(4, 21, 8, 24, wood[6]); c.hline(4, 8, 21, ced[6]); c.vline(8, 21, 24, wood[4])
    c.set(5, 22, wht[6]); c.set(6, 22, wht[6]); c.set(5, 23, red[4])

    # Row 3, Col 2 (x=12..18, y=20..24): Overflowing white/cream envelopes & red/blue airmail
    c.hline(13, 17, 21, cw[5]); c.set(17, 21, blu[4])
    c.hline(12, 18, 22, wht[6]); c.set(12, 22, red[4]); c.set(18, 22, blu[4])
    c.hline(12, 17, 23, crm[6])
    c.hline(13, 18, 24, wht[6]); c.set(16, 24, cw[4])

    # Row 3, Col 3 (x=21..26, y=20..24): Manila document envelopes + white packet
    c.rect(21, 21, 24, 24, crm[4]); c.hline(21, 24, 21, crm[5])
    c.set(22, 22, wht[6])
    c.vline(25, 22, 24, wht[6]); c.vline(26, 22, 24, cw[4])

    # --- Steel & Wood Base Kickplate & Grounded Floor Shadow (y=26..31) ---
    c.hline(2, 19, 26, wood[4]); c.hline(20, 28, 26, wood[3])
    c.hline(2, 28, 27, stl[1]); c.set(2, 27, stl[3]); c.set(27, 27, stl[2])
    c.hline(1, 29, 28, kuro[0])

    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-po-sorting-shelf.png")


# =============================================================================
# 7. jp-ogv2-in-kr-manga-shelf.png (32x32, 2x2)
# Karaoke lounge / manga-cafe dark-walnut bookcase packed w/ tankobon spines
# =============================================================================
def gen_kr_manga_shelf() -> Path:
    c = Canvas(32, 32)
    dw, wood, kuro = R["darkwood"], R["wood"], R["kuro"]
    wht, cw, crm = R["white"], R["coolwhite"], R["cream"]
    red, gls, blu, yel, org, pnk, grn, tel = (
        R["red"], R["glass"], R["blue"], R["yellow"], R["orange"], R["pink"], R["green"], R["teal"]
    )

    # --- Dark-Walnut 3/4 Top Ledge (x=1..29, y=2..8 -> 7px top depth) ---
    c.hline(2, 28, 2, dw[0])
    c.vline(1, 3, 28, dw[0])
    c.vline(29, 3, 28, dw[0])

    for y in range(3, 7):
        for x in range(2, 29):
            if y == 3:
                col = dw[5] if x < 19 else dw[4]
            elif x == 2:
                col = dw[5]
            elif x >= 27:
                col = dw[2]
            elif (x + y * 3) % 11 == 0:
                col = wood[3]                       # warm dark-walnut woodgrain streak
            else:
                col = dw[4] if x < 18 else dw[3]
            c.set(x, y, col)

    # Small yellow/crimson "NEW / 新刊" index standee + flat-stacked manga on top
    c.hline(5, 8, 2, red[4])
    c.rect(5, 3, 8, 4, yel[5]); c.set(6, 3, red[4]); c.set(7, 3, wht[6])
    c.hline(5, 9, 5, dw[2])
    # 2 flat-stacked tankobon volumes on right top (x=20..25, y=3..5)
    c.hline(20, 24, 3, gls[6]); c.set(25, 3, blu[4])
    c.hline(20, 25, 4, wht[6]); c.set(20, 4, red[4])
    c.hline(20, 25, 5, dw[2])

    # Crisp sunlit walnut front cornice lip (y=7) + overhang shadow (y=8)
    c.hline(2, 19, 7, wood[4]); c.hline(20, 28, 7, dw[5])
    c.hline(2, 28, 8, dw[0])

    # --- Dark-Walnut Frame Stiles, Center Divider & 3 Packed Tankobon Shelves (y=9..26) ---
    for y in range(9, 27):
        c.set(2, y, dw[5] if y < 19 else dw[4])
        c.set(15, y, dw[4] if y < 19 else dw[3])    # center bookcase divider
        c.set(27, y, dw[3] if y < 19 else dw[2])
        c.set(28, y, dw[1])

    # Deep recessed walnut shadow behind books
    c.rect(3, 9, 14, 25, dw[0])
    c.rect(16, 9, 26, 25, dw[0])

    # Walnut shelf boards at y=14, y=20, and bottom rail y=26 w/ genre index tags!
    for sy, tag_col, tag_x in ((14, red[4], 6), (20, gls[6], 19), (26, yel[5], 9)):
        c.hline(3, 14, sy, dw[5]); c.hline(16, 26, sy, dw[4])
        if sy < 26:
            c.set(tag_x, sy, tag_col); c.set(tag_x + 1, sy, wht[6]); c.set(tag_x + 2, sy, wht[6])

    # Helper to draw a tight row of slim 1px-wide tankobon manga series spines
    # Each entry: (main_spine_col, top_label_col, bottom_band_col, tall: bool)
    W = wht[6]; CW = cw[4]; CR = crm[6]
    RD = red[4]; R2 = red[3]
    SB = gls[6]; BL = blu[4]
    YL = yel[5]; OR = org[4]
    PK = pnk[5]; GR = grn[4]; TL = tel[5]

    def fill_manga_bay(x_start: int, y_top: int, specs: list[tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int], bool]]) -> None:
        for i, (main_c, top_c, bot_c, is_tall) in enumerate(specs):
            bx = x_start + i
            if is_tall:
                c.set(bx, y_top, crm[5])            # top page edge of tall wide-ban volume
                c.set(bx, y_top + 1, top_c)
                c.set(bx, y_top + 2, main_c)
                c.set(bx, y_top + 3, main_c)
                c.set(bx, y_top + 4, bot_c)
            else:
                c.set(bx, y_top + 1, top_c)
                c.set(bx, y_top + 2, main_c)
                c.set(bx, y_top + 3, main_c)
                c.set(bx, y_top + 4, bot_c)

    # Shelf 1 (y=9..13): Shonen Jump white run, Crimson run, Sky-Blue run | Yellow, White, Teal, Red
    fill_manga_bay(3, 9, [
        (W,  RD, RD, False), (CW, RD, RD, False), (W,  RD, RD, False),  # 3-vol white Jump series
        (RD, W,  YL, True),  (R2, W,  YL, True),                        # 2-vol crimson series
        (SB, BL, W,  False), (SB, BL, W,  False), (BL, W,  SB, False),  # 3-vol sky-blue series
        (YL, RD, OR, False), (YL, RD, OR, False),                       # 2-vol yellow series
        (W,  GR, GR, True),  (CW, GR, GR, True),                        # 2-vol white/green series
    ])
    fill_manga_bay(16, 9, [
        (SB, W,  BL, True),  (SB, W,  BL, True),                        # 2-vol sky-blue wide-ban
        (W,  BL, BL, False), (CW, BL, BL, False), (W,  BL, BL, False),  # 3-vol white series
        (PK, W,  RD, False), (PK, W,  RD, False),                       # 2-vol pastel-pink shojo
        (YL, OR, W,  False), (OR, YL, W,  False),                       # 2-vol yellow/amber
        (RD, W,  R2, True),  (R2, W,  RD, True),                        # 2-vol crimson
    ])

    # Shelf 2 (y=15..19): Sky-Blue run, Yellow run, White run, Red run | White, Crimson, Sky-Blue, Green
    fill_manga_bay(3, 15, [
        (SB, W,  BL, False), (BL, W,  SB, False), (SB, W,  BL, False),
        (YL, RD, OR, True),  (YL, RD, OR, True),
        (W,  RD, BL, False), (CW, RD, BL, False), (W,  RD, BL, False), (CR, RD, BL, False),
        (RD, YL, R2, False), (R2, YL, RD, False), (TL, W,  GR, False),
    ])
    fill_manga_bay(16, 15, [
        (W,  OR, OR, False), (CW, OR, OR, False), (W,  OR, OR, False),
        (RD, W,  YL, True),  (R2, W,  YL, True),  (RD, W,  YL, True),
        (SB, BL, W,  False), (SB, BL, W,  False),
        (GR, W,  YL, False), (YL, GR, W,  False), (W,  BL, RD, False),
    ])

    # Shelf 3 (y=21..25): Crimson, White, Yellow, Sky-Blue | Yellow, Sky-Blue, White + leaning volume
    fill_manga_bay(3, 21, [
        (RD, W,  R2, True),  (R2, W,  RD, True),  (RD, W,  R2, True),
        (W,  BL, BL, False), (CW, BL, BL, False), (W,  BL, BL, False),
        (YL, RD, OR, False), (YL, RD, OR, False), (OR, W,  YL, False),
        (SB, W,  BL, False), (BL, W,  SB, False), (PK, W,  PK, False),
    ])
    fill_manga_bay(16, 21, [
        (YL, RD, W,  False), (YL, RD, W,  False),
        (SB, BL, W,  True),  (BL, SB, W,  True),  (SB, BL, W,  True),
        (W,  RD, RD, False), (CW, RD, RD, False), (W,  RD, RD, False),
    ])
    # Slightly leaning manga volume + steel L-bookend at right end of Shelf 3 (x=24..26, y=22..25)
    c.set(24, 22, red[4]); c.set(24, 23, wht[6]); c.set(25, 24, red[4]); c.set(25, 25, red[3])
    c.vline(26, 23, 25, R["steel"][4])              # metal bookend

    # --- Dark-Walnut Plinth Base & Grounded Floor Shadow (y=27..31) ---
    c.hline(2, 28, 27, dw[2]); c.set(2, 27, dw[4])
    c.hline(1, 29, 28, dw[0])

    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-kr-manga-shelf.png")


# =============================================================================
# 8. jp-ogv2-in-kr-rental-shelf.png (32x32, 2x2)
# Karaoke box rental prop shelf w/ wireless mics, tambourines, maracas & hats
# =============================================================================
def gen_kr_rental_shelf() -> Path:
    c = Canvas(32, 32)
    ced, wood, fw, dw, kuro, stl = R["cedar"], R["wood"], R["floorwood"], R["darkwood"], R["kuro"], R["steel"]
    wht, cw, crm = R["white"], R["coolwhite"], R["cream"]
    red, yel, org, blu, gls, grn, pnk, tel = (
        R["red"], R["yellow"], R["orange"], R["blue"], R["glass"], R["green"], R["pink"], R["teal"]
    )

    # --- Visible Warm Wooden 3/4 Top Ledge (x=1..29, y=2..8 -> 7px top depth) ---
    c.hline(2, 28, 2, dw[0])
    c.vline(1, 3, 28, dw[0])
    c.vline(29, 3, 28, dw[0])

    for y in range(3, 7):
        for x in range(2, 29):
            if y == 3:
                col = ced[6] if x < 20 else ced[5]
            elif x == 2:
                col = ced[6]
            elif x >= 27:
                col = wood[4]
            else:
                col = ced[5] if x < 18 else fw[4]
            c.set(x, y, col)

    # Top Props: Glowing Denmoku Karaoke Touch Tablet on Dock (x=5..11, y=2..5) + Mic Cover Cup (x=20..24)
    c.hline(6, 12, 6, wood[3])
    c.rect(5, 2, 11, 5, kuro[2])
    c.rect(6, 3, 10, 4, pnk[4]); c.set(6, 3, wht[6]); c.set(7, 3, gls[6]); c.set(9, 4, yel[5])
    # Small basket of colorful disposable mic covers on right top (x=20..24, y=3..5)
    c.hline(20, 24, 3, pnk[5]); c.set(22, 3, yel[5]); c.set(23, 3, gls[6])
    c.hline(20, 24, 4, crm[6]); c.hline(20, 24, 5, wood[4])

    # Crisp wooden front cornice lip (y=7) + overhang shadow (y=8)
    c.hline(2, 19, 7, ced[6]); c.hline(20, 28, 7, ced[5])
    c.hline(2, 28, 8, dw[0])

    # --- Open Rental Cabinet Frame & 3 Prop Shelves (y=9..26) ---
    for y in range(9, 27):
        c.set(2, y, ced[6] if y < 19 else ced[5])
        c.set(27, y, wood[5] if y < 19 else wood[4])
        c.set(28, y, dw[2])

    c.rect(3, 9, 26, 25, dw[1])                     # warm recessed mahogany back panel
    for sy in (9, 15, 21):
        c.hline(3, 26, sy, dw[0])                   # crisp shelf under-shadow
    for sy in (14, 20, 26):
        c.hline(3, 18, sy, ced[5]); c.hline(19, 26, sy, wood[5])

    # --- Shelf 1 (y=9..13): 4 Wireless Microphones on Twin Dual Charging Docks + Songbook ---
    # Helper to draw a dual wireless mic charger dock (width 7px) holding 2 upright mics
    def mic_dock(dx: int, ring1: tuple[int, int, int, int], ring2: tuple[int, int, int, int]) -> None:
        # Left mic (dx+1..dx+2) & Right mic (dx+4..dx+5)
        for mx, rcol in ((dx + 1, ring1), (dx + 4, ring2)):
            c.set(mx, 9, wht[6]); c.set(mx + 1, 9, stl[5])     # silver mesh mic grille head
            c.set(mx, 10, stl[6]); c.set(mx + 1, 10, stl[3])
            c.set(mx, 11, rcol); c.set(mx + 1, 11, kuro[2])    # colored anti-roll ring!
        # Sleek charcoal dual charging cradle base (y=12..13) w/ glowing LEDs
        c.rect(dx, 12, dx + 6, 13, kuro[1])
        c.hline(dx, dx + 6, 12, kuro[3])
        c.set(dx + 1, 13, grn[5]); c.set(dx + 5, 13, red[5])   # charge indicator LEDs!

    mic_dock(4, red[4], blu[5])
    mic_dock(13, yel[5], grn[5])
    # Thick karaoke songbook album leaning on right of Shelf 1 (x=22..25, y=10..13)
    c.rect(22, 10, 25, 13, blu[4]); c.vline(22, 10, 13, gls[6]); c.set(24, 11, wht[6]); c.set(24, 12, yel[5])

    # --- Shelf 2 (y=15..19): Bright Red & Gold Tambourines + Colorful Fiesta Maracas ---
    # 1) Crimson Half-Moon/Ring Tambourine w/ Gold Brass Jingle Zils (x=4..9, y=15..19)
    c.hline(5, 8, 15, red[5]); c.set(5, 15, yel[5]); c.set(8, 15, yel[5])
    c.set(4, 16, yel[5]); c.set(5, 16, red[4]); c.set(8, 16, red[4]); c.set(9, 16, yel[5])
    c.set(4, 17, red[5]); c.set(9, 17, red[3])
    c.set(4, 18, yel[5]); c.set(5, 18, red[4]); c.set(8, 18, red[3]); c.set(9, 18, yel[4])
    c.hline(5, 8, 19, kuro[2])                      # black padded grip bar at bottom

    # 2) Bright Gold Star/Ring Tambourine w/ Silver Jingles (x=11..16, y=15..19)
    c.hline(12, 15, 15, yel[5]); c.set(12, 15, wht[6]); c.set(15, 15, wht[6])
    c.set(11, 16, wht[6]); c.set(12, 16, org[4]); c.set(15, 16, org[4]); c.set(16, 16, stl[6])
    c.set(11, 17, yel[5]); c.set(16, 17, org[4])
    c.set(11, 18, wht[6]); c.set(12, 18, yel[4]); c.set(15, 18, org[3]); c.set(16, 18, stl[5])
    c.hline(12, 15, 19, org[3])

    # 3) Crossed/Paired Fiesta Maracas (x=18..25, y=15..19)
    # Left maraca: coral-red & yellow striped gourd + wooden handle
    c.set(19, 15, org[5]); c.set(20, 15, red[4])
    c.set(18, 16, yel[5]); c.set(19, 16, yel[5]); c.set(20, 16, org[4])
    c.set(19, 17, red[4]); c.set(20, 17, red[3])
    c.set(20, 18, ced[6]); c.set(21, 19, ced[5])
    # Right maraca: turquoise-teal & yellow striped gourd + wooden handle
    c.set(23, 15, tel[5]); c.set(24, 15, tel[4])
    c.set(23, 16, yel[5]); c.set(24, 16, yel[5]); c.set(25, 16, tel[3])
    c.set(23, 17, tel[4]); c.set(24, 17, tel[3])
    c.set(23, 18, ced[6]); c.set(22, 19, wood[5])

    # --- Shelf 3 (y=21..25): Folded Party Costume Hats, Gold Crown & Cosplay Headbands ---
    # 1) Pink Polka Cone Party Hat w/ Yellow Pom-Pom & White Trim (x=4..8, y=21..25)
    c.set(6, 21, yel[5])                            # fluffy top pom-pom
    c.set(5, 22, pnk[5]); c.set(6, 22, pnk[4])
    c.set(5, 23, pnk[5]); c.set(6, 23, wht[6]); c.set(7, 23, pnk[3])
    c.set(4, 24, pnk[4]); c.set(5, 24, pnk[5]); c.set(6, 24, pnk[4]); c.set(7, 24, yel[5]); c.set(8, 24, pnk[3])
    c.hline(4, 8, 25, wht[6])                       # fluffy white brim

    # 2) Glittering Gold Party Crown / Silk Hat w/ Ruby Gem (x=10..15, y=22..25)
    c.set(10, 22, yel[5]); c.set(12, 22, wht[6]); c.set(13, 22, yel[5]); c.set(15, 22, org[4])
    c.hline(10, 15, 23, yel[5]); c.set(15, 23, org[4])
    c.hline(10, 15, 24, org[4]); c.set(12, 24, red[4]); c.set(14, 24, tel[5])  # jewel pips!
    c.hline(10, 15, 25, yel[5])

    # 3) White/Pink Bunny-Ear Headband + Folded Blue/Red Jester Party Cap (x=17..25, y=21..25)
    c.set(17, 21, wht[6]); c.set(19, 21, wht[6])    # upright bunny ears
    c.set(17, 22, pnk[5]); c.set(19, 22, pnk[5])
    c.hline(17, 19, 23, wht[6]); c.set(17, 24, cw[4]); c.set(19, 24, cw[4])
    # Folded two-tone sky-blue & crimson jester cap w/ gold bell (x=21..25, y=22..25)
    c.set(22, 22, blu[5]); c.set(24, 22, red[4]); c.set(25, 22, yel[5])
    c.set(21, 23, gls[6]); c.set(22, 23, blu[4]); c.set(23, 23, red[5]); c.set(24, 23, red[3])
    c.hline(21, 25, 24, yel[5])
    c.hline(21, 25, 25, red[3]); c.set(21, 25, blu[4]); c.set(22, 25, blu[3])

    # --- Wooden Apron Base & Grounded Floor Shadow (y=27..31) ---
    c.hline(2, 28, 27, dw[3]); c.set(2, 27, wood[5])
    c.hline(1, 29, 28, dw[0])

    for x in range(2, 31):
        c.shadow(x, 29, core=(3 <= x <= 29))
    for x in range(3, 30):
        c.shadow(x, 30, core=False)
    for y in range(21, 29):
        c.shadow(30, y, core=(y >= 25))
        if y >= 26:
            c.shadow(31, y, core=False)

    return c.save("jp-ogv2-in-kr-rental-shelf.png")


# =============================================================================
# 9. jp-ogv2-in-kr-speaker.png (16x32, 1x2)
# Karaoke-room floor-standing dark wood & charcoal hi-fi speaker tower
# =============================================================================
def gen_kr_speaker() -> Path:
    c = Canvas(16, 32)
    dw, wood, kuro, stl, cw, wht = R["darkwood"], R["wood"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    gls, blu, yel, org = R["glass"], R["blue"], R["yellow"], R["orange"]

    # --- Beveled Dark-Wood & Charcoal 3/4 Top Cabinet Surface (x=2..13, y=2..8 -> 6px top) ---
    c.hline(3, 12, 2, kuro[0])
    c.vline(2, 3, 28, dw[0])
    c.vline(13, 3, 28, kuro[0])

    for y in range(3, 7):
        c.set(3, y, dw[5] if y <= 4 else wood[4])   # dark-walnut left top cheek
        c.set(12, y, dw[3])                         # dark-walnut right top cheek
        for x in range(4, 12):
            if y == 3:
                col = kuro[5] if x < 9 else kuro[4]
            elif (x + y) == 8:
                col = stl[4]                        # subtle brushed top sheen
            else:
                col = kuro[4] if x < 9 else kuro[3]
            c.set(x, y, col)

    # Crisp beveled front top lip (y=7) + recessed baffle seam (y=8)
    c.set(3, 7, wood[5]); c.hline(4, 9, 7, stl[5]); c.hline(10, 11, 7, kuro[5]); c.set(12, 7, dw[4])
    c.hline(3, 12, 8, kuro[0])

    # --- Dark-Walnut Side Cheeks & Matte-Charcoal Acoustic Front Baffle (y=9..27) ---
    for y in range(9, 28):
        c.set(3, y, dw[5] if y < 19 else dw[4])
        c.set(12, y, dw[3] if y < 19 else dw[2])
    c.rect(4, 9, 11, 27, kuro[1])

    # Top Dome Tweeter (x=6..9, y=9..11) + Tiny Glowing Blue Power LED at (10, 10)
    c.hline(6, 9, 9, kuro[4]); c.set(7, 9, stl[5])
    c.set(6, 10, stl[4]); c.set(7, 10, wht[6]); c.set(8, 10, cw[4]); c.set(9, 10, kuro[3])
    c.hline(6, 9, 11, kuro[2])
    # Glowing Blue Power LED w/ subtle halo
    c.set(10, 10, gls[6]); c.set(10, 11, blu[4])

    # Helper to paint a crisp 6x6 recessed circular woofer cone + subtle silver dust-cap
    def paint_woofer(y0: int) -> None:
        # Outer brushed gunmetal trim ring (6x6 w/ clipped corners -> crisp octagon/circle)
        c.hline(6, 9, y0, stl[5])
        c.hline(6, 9, y0 + 5, kuro[3])
        c.vline(5, y0 + 1, y0 + 4, stl[4])
        c.vline(10, y0 + 1, y0 + 4, kuro[3])
        c.set(5, y0 + 1, stl[5]); c.set(9, y0, stl[4])

        # Dark recessed paper/kevlar cone surround (4x4 interior: x=6..9, y=y0+1..y0+4)
        c.rect(6, y0 + 1, 9, y0 + 4, kuro[0])
        c.set(6, y0 + 1, kuro[2]); c.set(9, y0 + 4, kuro[2])

        # Subtle 2x2 silver center dust-cap (x=7..8, y=y0+2..y0+3)
        c.set(7, y0 + 2, cw[5]); c.set(8, y0 + 2, stl[5])
        c.set(7, y0 + 3, stl[5]); c.set(8, y0 + 3, stl[3])

    # Twin Circular Woofer Cones (Upper y=13..18, Lower y=20..25)
    paint_woofer(13)
    paint_woofer(20)

    # Bottom Bass-Reflex Port Slot & Tiny Brass Hi-Fi Emblem (y=26..27)
    c.hline(6, 9, 26, kuro[0])
    c.set(7, 27, yel[5]); c.set(8, 27, org[4])

    # --- Outrigger Isolation Plinth, Silver Spike Feet & Floor Shadow (y=28..31) ---
    c.hline(2, 13, 28, kuro[2])
    c.set(3, 28, stl[6]); c.set(12, 28, stl[4])     # silver isolation feet glints
    c.hline(2, 13, 29, kuro[0])

    for x in range(3, 15):
        c.shadow(x, 30, core=(4 <= x <= 13))
    for x in range(4, 14):
        c.shadow(x, 31, core=False)
    for y in range(23, 30):
        c.shadow(14, y, core=(y >= 26))
        if y >= 27:
            c.shadow(15, y, core=False)

    return c.save("jp-ogv2-in-kr-speaker.png")


# =============================================================================
# 10. jp-ogv2-in-pb-bicycle.png (16x32, 1x2) [QA REDRAW -> c44_jp_vehs2/pieces]
# PROPORTION FIX: Top y=0..11 strictly transparent! Compact Japanese mamachari
# parked 3/4 diagonally in y=12..30 w/ clear twin wheels, spokes, crimson frame,
# handlebars, brown front basket, dark leather saddle & grounded shadow.
# =============================================================================
def gen_pb_bicycle() -> Path:
    c = Canvas(16, 32)
    kuro, asp, stl, cw, wht = R["kuro"], R["asphalt"], R["steel"], R["coolwhite"], R["white"]
    red, ced, wood, dw, crm, yel = R["red"], R["cedar"], R["wood"], R["darkwood"], R["cream"], R["yellow"]

    # --- Grounded Soft 2-Tone Diagonal Shadow (y=26..30, leaving y=0..11 100% CLEAR) ---
    for x in range(1, 7):
        c.shadow(x, 26, core=(2 <= x <= 5))
        c.shadow(x, 27, core=(2 <= x <= 6))
    for x in range(4, 11):
        c.shadow(x, 28, core=(6 <= x <= 10))
    for x in range(8, 15):
        c.shadow(x, 29, core=(9 <= x <= 13))
    for x in range(9, 15):
        c.shadow(x, 30, core=False)
    c.shadow(0, 26, core=False); c.shadow(15, 29, core=False)

    # --- Rear Wheel (NW/Left: x=1..6, y=19..26 -> 6x8 3/4 Wheel w/ Bright Spokes) ---
    # Rear silver carrier rack (x=1..4, y=18) + red tail reflector at (1, 19)
    c.hline(1, 4, 18, stl[5]); c.set(2, 18, cw[5])
    c.set(1, 19, red[5])
    c.hline(2, 5, 19, cw[5])                        # silver rear fender arch
    # Dark-grey rubber tire ring
    c.hline(2, 5, 20, asp[2])
    c.vline(1, 21, 24, asp[1]); c.set(1, 25, kuro[0])
    c.vline(6, 21, 24, kuro[0]); c.set(5, 25, asp[1])
    c.hline(2, 5, 26, kuro[0])
    # Crisp bright silver spokes & hub inside rear wheel (x=2..5, y=21..25)
    c.set(2, 21, stl[6]); c.set(3, 21, cw[5]);  c.set(4, 21, stl[4]); c.set(5, 21, asp[2])
    c.set(2, 22, cw[5]);  c.set(3, 22, stl[5]); c.set(4, 22, wht[6]); c.set(5, 22, stl[4])
    c.set(2, 23, stl[4]); c.set(3, 23, wht[6]); c.set(4, 23, stl[5]); c.set(5, 23, cw[5])
    c.set(2, 24, asp[2]); c.set(3, 24, stl[5]); c.set(4, 24, cw[5]);  c.set(5, 24, stl[4])
    c.set(2, 25, asp[1]); c.set(3, 25, stl[4]); c.set(4, 25, stl[3])
    # Double kickstand at rear hub (x=2..4, y=26..27)
    c.set(2, 27, stl[3]); c.set(4, 27, stl[2])

    # --- Front Wheel (SE/Right: x=9..14, y=21..28 -> 6x8 3/4 Wheel w/ Bright Spokes) ---
    c.hline(9, 12, 20, red[4]); c.set(10, 20, red[5])  # crimson front fender arch
    c.hline(10, 13, 21, asp[2]); c.set(11, 21, asp[3])
    c.vline(9, 22, 26, asp[1]); c.set(9, 27, kuro[0])
    c.vline(14, 22, 26, kuro[0]); c.set(14, 27, kuro[0])
    c.hline(10, 13, 28, kuro[0])
    # Crisp bright silver spokes & hub inside front wheel (x=10..13, y=22..27)
    c.set(10, 22, stl[6]); c.set(11, 22, cw[5]);  c.set(12, 22, stl[4]); c.set(13, 22, asp[2])
    c.set(10, 23, cw[5]);  c.set(11, 23, stl[5]); c.set(12, 23, wht[6]); c.set(13, 23, stl[4])
    c.set(10, 24, stl[4]); c.set(11, 24, wht[6]); c.set(12, 24, stl[5]); c.set(13, 24, cw[5])
    c.set(10, 25, stl[5]); c.set(11, 25, stl[4]); c.set(12, 25, cw[5]);  c.set(13, 25, stl[4])
    c.set(10, 26, asp[2]); c.set(11, 26, stl[5]); c.set(12, 26, stl[4]); c.set(13, 26, asp[1])
    c.set(10, 27, asp[1]); c.set(11, 27, stl[3]); c.set(12, 27, asp[1]); c.set(13, 27, kuro[0])

    # --- Crimson Curved Step-Through Frame, Chain-Guard & Front Fork (x=4..11, y=17..25) ---
    # Seatpost & crimson seat-tube
    c.set(5, 17, stl[6])
    c.set(5, 18, red[5]); c.set(6, 19, red[5]); c.set(6, 20, red[4]); c.set(6, 21, red[4]); c.set(7, 22, red[3])
    # Head-tube & front fork down to front axle (11, 24)
    c.set(10, 17, red[5]); c.set(10, 18, red[5]); c.set(10, 19, red[4])
    c.set(10, 21, red[4]); c.set(10, 22, stl[6]); c.set(11, 23, stl[6])
    # Swooping U-shaped step-through down-tube (x=7..9, y=19..23)
    c.set(9, 19, red[5]); c.set(9, 20, red[4])
    c.set(8, 21, red[5]); c.set(8, 22, red[4]); c.set(7, 23, red[3])
    # Silver chain-guard & pedal crank bridging rear hub to bottom bracket (x=4..8, y=23..25)
    c.hline(4, 7, 23, cw[5]); c.set(7, 23, wht[6])
    c.hline(4, 7, 24, stl[4])
    c.set(7, 25, kuro[1]); c.set(8, 25, stl[3])     # foreground pedal

    # --- Dark Leather Saddle (x=3..6, y=15..16) ---
    c.hline(3, 5, 15, dw[4]); c.set(6, 15, dw[3])
    c.hline(3, 6, 16, dw[1]); c.set(3, 16, kuro[1])

    # --- Wide Silver Handlebars w/ Dark Grips (x=7..13, y=12..16) ---
    c.set(11, 12, wht[6]); c.set(12, 12, stl[6]); c.set(13, 12, kuro[1])  # far handlebar + grip
    c.set(10, 13, wht[6]); c.set(10, 14, stl[6]); c.set(10, 15, stl[5]); c.set(10, 16, stl[5])  # chrome stem
    c.set(9, 13, wht[6]); c.set(8, 14, stl[6]); c.set(7, 14, kuro[1])     # near swept handlebar + grip

    # --- Brown Front Wire Mamachari Basket (x=11..15, y=14..19) ---
    c.hline(11, 15, 14, ced[6]); c.set(15, 14, ced[5])  # sunlit brown basket rim
    for by in range(15, 19):
        c.set(11, by, ced[5])
        c.set(15, by, wood[3])
        for bx in range(12, 15):
            if by == 15 and bx in (12, 13):
                c.set(bx, by, crm[6])               # small cream shopping bag peeking in basket!
            else:
                c.set(bx, by, wood[5] if (bx + by) % 2 == 0 else dw[2])
    c.hline(11, 14, 19, wood[3])
    c.set(11, 19, yel[5])                           # tiny dynamo headlight glint!

    # Safety assertion: top y=0..11 must be strictly transparent
    for ty in range(0, 12):
        for tx in range(16):
            assert c.px[tx, ty][3] == 0, f"Unexpected opaque pixel at ({tx},{ty})"

    return c.save("jp-ogv2-in-pb-bicycle.png", out_dir=C44_PIECES_DIR)


# =============================================================================
# 11. jp-ogv2-in-mc-bike-rack.png (16x32, 1x2) [QA REDRAW -> c44_jp_vehs2/pieces]
# PROPORTION FIX: Top y=0..10 strictly transparent! Compact galvanized steel
# wheel-rack stall + sky-blue/white Japanese commuter bicycle parked 3/4
# diagonally into the curved metal wheel-hoop slot (y=11..30).
# =============================================================================
def gen_mc_bike_rack() -> Path:
    c = Canvas(16, 32)
    kuro, asp, stl, cw, wht = R["kuro"], R["asphalt"], R["steel"], R["coolwhite"], R["white"]
    gls, blu, yel, red, dw = R["glass"], R["blue"], R["yellow"], R["red"], R["darkwood"]

    # --- Grounded Soft 2-Tone Shadow Under Rack Stall & Bicycle (y=26..30, y=0..10 CLEAR) ---
    for x in range(0, 9):
        c.shadow(x, 26, core=(1 <= x <= 7))
        c.shadow(x, 27, core=(1 <= x <= 8))
    for x in range(2, 15):
        c.shadow(x, 28, core=(4 <= x <= 13))
    for x in range(7, 15):
        c.shadow(x, 29, core=(9 <= x <= 13))
    for x in range(9, 14):
        c.shadow(x, 30, core=False)
    c.shadow(15, 28, core=False)

    # --- Galvanized Steel Ground Base Rail & Rear Hoop Leg (x=0..9, y=16..28) ---
    c.hline(1, 7, 25, stl[4])
    c.hline(0, 8, 26, cw[4]); c.set(0, 26, stl[5]); c.set(8, 26, stl[3])
    c.hline(0, 8, 27, stl[2]); c.set(2, 27, kuro[1]); c.set(7, 27, kuro[1])  # anchor bolts
    # Rear leg of U-shaped galvanized wheel-hoop (behind front wheel)
    c.vline(4, 17, 20, stl[4])

    # --- Front Wheel Slotted Inside Rack (NW/Left: x=2..7, y=19..26) ---
    c.hline(3, 6, 19, wht[6])                       # crisp white front fender
    c.hline(3, 6, 20, asp[2])
    c.vline(2, 21, 24, asp[1])
    c.vline(7, 21, 24, kuro[0]); c.set(6, 25, asp[1])
    c.hline(3, 6, 26, kuro[0])
    # Bright spokes & hub inside front wheel (x=3..6, y=21..25)
    c.set(3, 21, stl[6]); c.set(4, 21, cw[5]);  c.set(5, 21, stl[4]); c.set(6, 21, asp[2])
    c.set(3, 22, cw[5]);  c.set(4, 22, wht[6]); c.set(5, 22, stl[5]); c.set(6, 22, stl[4])
    c.set(3, 23, stl[5]); c.set(4, 23, stl[4]); c.set(5, 23, wht[6]); c.set(6, 23, cw[5])
    c.set(3, 24, asp[2]); c.set(4, 24, stl[5]); c.set(5, 24, cw[5]);  c.set(6, 24, stl[4])
    c.set(3, 25, stl[4]); c.set(4, 25, stl[3]); c.set(5, 25, asp[1])

    # --- Foreground Galvanized U-Shaped Wheel-Hoop Bar Clamping Front Wheel (x=0..5, y=16..26) ---
    c.hline(1, 3, 16, wht[6]); c.set(4, 16, stl[5])  # top U-bend of metal rack bar
    c.set(0, 17, yel[5]); c.set(1, 17, wht[6])       # yellow parking stall number tag #1 + steel post
    c.vline(1, 18, 25, stl[6]); c.vline(0, 18, 25, stl[3])
    # Angled galvanized wheel-guide clamp bar embracing lower tire (x=2..5, y=24..25)
    c.set(2, 24, wht[6]); c.set(3, 24, cw[5]); c.set(4, 25, stl[6]); c.set(5, 25, stl[5])

    # --- Rear Wheel Extending 3/4 SE (x=9..14, y=20..27) ---
    c.hline(10, 13, 19, wht[6]); c.set(14, 19, red[5])  # white rear fender + red tail reflector
    c.hline(10, 13, 20, asp[2]); c.set(11, 20, asp[3])
    c.vline(9, 21, 25, asp[1]); c.set(9, 26, kuro[0])
    c.vline(14, 21, 25, kuro[0]); c.set(14, 26, kuro[0])
    c.hline(10, 13, 27, kuro[0])
    # Bright silver spokes & hub inside rear wheel (x=10..13, y=21..26)
    c.set(10, 21, stl[6]); c.set(11, 21, cw[5]);  c.set(12, 21, stl[4]); c.set(13, 21, asp[2])
    c.set(10, 22, cw[5]);  c.set(11, 22, stl[5]); c.set(12, 22, wht[6]); c.set(13, 22, stl[4])
    c.set(10, 23, stl[4]); c.set(11, 23, wht[6]); c.set(12, 23, stl[5]); c.set(13, 23, cw[5])
    c.set(10, 24, stl[5]); c.set(11, 24, stl[4]); c.set(12, 24, cw[5]);  c.set(13, 24, stl[4])
    c.set(10, 25, asp[2]); c.set(11, 25, stl[5]); c.set(12, 25, stl[4]); c.set(13, 25, asp[1])
    c.set(10, 26, asp[1]); c.set(11, 26, stl[3]); c.set(12, 26, asp[1]); c.set(13, 26, kuro[0])

    # --- Sky-Blue & White Commuter Frame, Chain-Guard & Rear Rack (x=5..14, y=16..24) ---
    # Head-tube & front fork into front wheel
    c.set(6, 16, gls[6]); c.set(6, 17, blu[5]); c.set(6, 18, blu[4])
    c.set(5, 20, stl[6]); c.set(5, 21, stl[6])
    # Curved sky-blue step-through tube + seat tube
    c.set(7, 19, gls[6]); c.set(7, 20, blu[5]); c.set(8, 21, gls[6]); c.set(8, 22, blu[4])
    c.set(10, 17, stl[6]); c.set(10, 18, blu[5]); c.set(9, 19, blu[5]); c.set(9, 20, blu[4]); c.set(9, 21, blu[3])
    # Crisp white chain-guard & crank (x=8..12, y=22..24)
    c.hline(8, 11, 23, wht[6]); c.set(12, 23, cw[5])
    c.hline(8, 11, 24, cw[4]); c.set(8, 24, kuro[1])
    # Rear silver carrier rack (x=11..14, y=18)
    c.hline(11, 14, 18, cw[5])

    # --- Dark Commuter Saddle (x=9..12, y=15..16) ---
    c.hline(9, 12, 15, dw[4]); c.set(10, 15, stl[4])
    c.hline(9, 12, 16, kuro[1])

    # --- Silver Wire Front Basket (x=1..5, y=13..16) & Wide Handlebars (x=4..9, y=11..15) ---
    c.hline(1, 5, 13, wht[6])                       # bright top rim of front wire basket
    for by in (14, 15):
        c.set(1, by, cw[5]); c.set(5, by, stl[4])
        for bx in (2, 3, 4):
            c.set(bx, by, stl[5] if (bx + by) % 2 == 0 else kuro[2])
    c.hline(2, 5, 16, stl[4])

    # Swept silver handlebars w/ dark grips (y=11..15)
    c.set(8, 11, kuro[1]); c.set(7, 11, wht[6]); c.set(6, 12, stl[6])      # far grip & bar
    c.set(6, 13, wht[6]); c.set(6, 14, stl[6]); c.set(6, 15, stl[5])       # stem
    c.set(5, 12, wht[6]); c.set(4, 13, kuro[1])                            # near bar & grip

    # Safety assertion: top y=0..10 must be strictly transparent
    for ty in range(0, 11):
        for tx in range(16):
            assert c.px[tx, ty][3] == 0, f"Unexpected opaque pixel at ({tx},{ty})"

    return c.save("jp-ogv2-in-mc-bike-rack.png", out_dir=C44_PIECES_DIR)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    os.makedirs(C44_PIECES_DIR, exist_ok=True)
    written = [
        gen_of_cabinet(),
        gen_of_desk_chair_e(),
        gen_of_server_rack(),
        gen_po_atm(),
        gen_po_box(),
        gen_po_sorting_shelf(),
        gen_kr_manga_shelf(),
        gen_kr_rental_shelf(),
        gen_kr_speaker(),
        gen_pb_bicycle(),
        gen_mc_bike_rack(),
    ]
    for p in written:
        print(f"Generated: {p.relative_to(REPO_ROOT)} ({Image.open(p).size})")


if __name__ == "__main__":
    main()
