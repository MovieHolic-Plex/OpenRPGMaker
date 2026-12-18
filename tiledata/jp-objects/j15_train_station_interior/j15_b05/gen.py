#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel Generator for J15 Japanese Train Station Interior — Batch j15_b05
(신칸센·특급열차·에키벤·침대열차 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people (strictly unmanned train interior & station concourse props)
  - True 3/4 top-down orthographic RPG perspective matching Form-Class A/B rules
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j15-shinkansen-seat", 4, 2, "B"),
    ("jp-j15-green-car-seat", 4, 2, "B"),
    ("jp-j15-shinkansen-cart", 3, 2, "B"),
    ("jp-j15-ekiben-shop-cnt", 4, 3, "A"),
    ("jp-j15-sleeper-bunk-2", 4, 3, "A"),
    ("jp-j15-train-washbasin", 2, 3, "A"),
    ("jp-j15-shinkansen-door", 4, 3, "A"),
    ("jp-j15-train-luggage-rk", 3, 3, "A"),
    ("jp-j15-station-souvenir", 4, 2, "B"),
    ("jp-j15-train-toilet-dr", 3, 3, "A"),
]


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 forbidden"
                assert c[:3] in ALLOWED_RGB, f"Color {c} outside fable-city.json"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def fill_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def stroke_rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, piece_id: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{piece_id}.png")


# ---------------------------------------------------------------------------
# 1. jp-j15-shinkansen-seat (4x2 = 64x32, Class B)
#    Sleek Japanese Shinkansen bullet-train plush blue 3-abreast reclining
#    seats with crisp white headrest covers and fold-down tray tables. NO people.
# ---------------------------------------------------------------------------
def gen_shinkansen_seat() -> None:
    cv = Canvas(64, 32)
    bl = P["blue"]
    nv = P["navy"]
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    ap = P["asphalt"]
    tl = P["teal"]
    gn = P["green"]

    # Ground contact shadow (shifted down-right for top-left light)
    cv.fill_rect(6, 27, 60, 29, ap[1])
    cv.hline(8, 59, 30, ap[1])

    # Central dual steel swivel pedestal base & under-seat footrest bar (N700 style)
    for px in (15, 44):
        cv.fill_rect(px, 24, px + 5, 28, sl[0])
        cv.fill_rect(px + 1, 24, px + 4, 27, sl[3])
        cv.vline(px + 1, 24, 27, sl[5])
        cv.hline(px - 1, px + 6, 28, sl[4])
    # Under-seat tubular footrest bar & structural crossbeam
    cv.hline(10, 53, 25, ku[2])
    cv.hline(10, 53, 26, sl[4])
    cv.hline(12, 51, 27, sl[2])

    # 3-abreast seat X-spans: Seat A (6..21), Seat B (24..39), Seat C (42..57)
    seat_spans = [(6, 21, 0), (24, 39, 0), (42, 57, 1)]  # Seat C slightly reclined +1y

    # Backrest outer contoured shells & plush blue upholstery (y=2..15)
    for idx, (sx1, sx2, dy) in enumerate(seat_spans):
        top_y = 2 + dy
        # Sculpted rounded top corners of Shinkansen backrest shell
        cv.fill_rect(sx1, top_y + 1, sx2, 15, nv[0])
        cv.hline(sx1 + 1, sx2 - 1, top_y, nv[1])

        # Crisp White Headrest Antimacassar Cover (top 3/4 thickness + draped front)
        # 2px 3/4 top rim of white linen cover
        cv.hline(sx1 + 2, sx2 - 2, top_y, wh[6])
        cv.hline(sx1 + 1, sx2 - 1, top_y + 1, wh[5])
        # Front face of white headrest cover (y = top_y+2 .. top_y+6)
        cv.fill_rect(sx1 + 2, top_y + 2, sx2 - 2, top_y + 6, wh[6])
        cv.vline(sx2 - 2, top_y + 2, top_y + 6, cw[4])  # right side shade
        # Subtle woven lace stripe & crisp bottom shadow fold on cover
        cv.hline(sx1 + 3, sx2 - 3, top_y + 5, cw[3])
        cv.hline(sx1 + 2, sx2 - 2, top_y + 7, nv[2])
        # Side shoulder bolsters peeking beside cover
        cv.vline(sx1 + 1, top_y + 2, top_y + 6, bl[3])
        cv.vline(sx2 - 1, top_y + 2, top_y + 6, bl[2])

        # Lower plush royal-blue Shinkansen moquette backrest (top_y+8 .. 14)
        cv.fill_rect(sx1 + 1, top_y + 8, sx2 - 1, 14, bl[2])
        cv.fill_rect(sx1 + 3, top_y + 8, sx2 - 3, 14, bl[3])
        # Subtle N700 geometric weave pattern ticks
        for wx in range(sx1 + 4, sx2 - 3, 3):
            cv.set(wx, top_y + 9, bl[4])
            cv.set(wx + 1, top_y + 11, nv[2])
        # Side lumbar bolster highlights
        cv.vline(sx1 + 1, top_y + 8, 14, bl[4])
        cv.vline(sx2 - 1, top_y + 8, 14, nv[1])

        # Iconic N700 silver aisle/corner grab handle on top-left corner of outer/middle seats
        if idx in (0, 2):
            hx = sx1 + 1 if idx == 0 else sx2 - 2
            cv.fill_rect(hx, top_y, hx + 1, top_y + 1, sl[5])
            cv.set(hx, top_y, wh[6])

    # Deep 3/4 Horizontal Plush Seat Cushion Planes (y=15..21 -> 7px deep! + front bolster y=22..24)
    for sx1, sx2, _ in seat_spans:
        cv.fill_rect(sx1, 15, sx2, 24, nv[0])
        # 7px 3/4 horizontal seat cushion top surface
        cv.fill_rect(sx1 + 1, 15, sx2 - 1, 21, bl[3])
        cv.hline(sx1 + 1, sx2 - 1, 15, nv[2])  # crease shadow at backrest base
        cv.fill_rect(sx1 + 2, 16, sx2 - 2, 20, bl[4])
        # Contoured thigh bolster division & woven moquette flecks
        for wx in range(sx1 + 4, sx2 - 3, 4):
            cv.set(wx, 17, bl[3])
            cv.set(wx + 1, 19, bl[5])
        # Crisp 1px front cushion edge highlight (y=21)
        cv.hline(sx1 + 1, sx2 - 1, 21, bl[5])
        # Front vertical seat cushion apron (y=22..24)
        cv.hline(sx1 + 1, sx2 - 1, 22, bl[2])
        cv.hline(sx1 + 1, sx2 - 1, 23, nv[2])
        cv.hline(sx1 + 1, sx2 - 1, 24, nv[0])

    # 4 Sculpted Brushed-Aluminum & Dark-Cap Armrests (x=3..5, 21..23, 39..41, 57..59)
    for ax in (3, 21, 39, 57):
        cv.fill_rect(ax, 13, ax + 2, 23, ku[0])
        # 3/4 top padded armrest cap (y=13..18)
        cv.fill_rect(ax + 1, 13, ax + 1, 18, ku[4])
        cv.vline(ax, 14, 18, ku[3])
        cv.set(ax + 1, 18, sl[6])  # chrome recline button tip
        # Brushed aluminum side skirt (y=19..22)
        cv.fill_rect(ax, 19, ax + 2, 22, sl[4])
        cv.vline(ax, 19, 22, sl[5])
        cv.vline(ax + 2, 19, 22, sl[2])

    # Deployed Sleek Fold-Down / Swivel Tray Tables over Left (Seat A) & Right (Seat C)
    # (Seat B left open so the deep 7px 3/4 plush seat cushion is 100% unobstructed too!)
    for tx1, tx2, has_tea in ((8, 19, True), (44, 55, False)):
        # Slim chrome support hinge arm connecting to armrest/side
        cv.vline(tx1 - 1, 15, 18, sl[4])
        # Cast shadow of tray onto blue cushion below
        cv.fill_rect(tx1 + 1, 19, tx2 + 1, 20, nv[1])
        # Tray table 3/4 horizontal plane (y=14..18 -> 5px deep sleek cream-grey tray)
        cv.fill_rect(tx1, 13, tx2, 19, sl[1])
        cv.fill_rect(tx1 + 1, 14, tx2 - 1, 17, cw[4])
        cv.hline(tx1 + 1, tx2 - 1, 14, cw[5])
        cv.hline(tx1 + 1, tx2 - 1, 18, wh[6])  # crisp 1px front bevel of tray table
        # Recessed circular cup-holder ring on tray
        cv.fill_rect(tx2 - 4, 15, tx2 - 2, 16, cw[2])
        cv.set(tx2 - 3, 15, sl[3])
        if has_tea:
            # Tiny green tea cup / bottle cap resting in Seat A's cup holder
            cv.set(tx2 - 3, 14, gn[4])
            cv.set(tx2 - 3, 15, gn[3])
            # Printed Shinkansen route guide groove on left of tray
            cv.hline(tx1 + 2, tx1 + 5, 16, tl[3])

    cv.save("jp-j15-shinkansen-seat")


# ---------------------------------------------------------------------------
# 2. jp-j15-green-car-seat (4x2 = 64x32, Class B)
#    Luxurious warm burgundy-and-gold Japanese Shinkansen Green Car wide
#    reclining twin seats with footrests and reading lamps. NO people.
# ---------------------------------------------------------------------------
def gen_green_car_seat() -> None:
    cv = Canvas(64, 32)
    mp = P["maple"]
    br = P["brick"]
    ak = P["aka"]
    yl = P["yellow"]
    sw = P["straw"]
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    sl = P["steel"]
    gn = P["green"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(5, 28, 60, 30, ap[1])

    # Central heavy walnut & brushed-brass pedestal base under twin first-class seats
    cv.fill_rect(14, 24, 21, 28, dw[0])
    cv.fill_rect(15, 25, 20, 27, sl[3])
    cv.fill_rect(42, 24, 49, 28, dw[0])
    cv.fill_rect(43, 25, 48, 27, sl[3])

    # Extra-wide 2-abreast Green Car seat spans: Left (7..27), Center Console (28..35), Right (36..56)
    twin_spans = [(7, 27, True), (36, 56, False)]

    # Warm Mahogany/Walnut Outer Seat Shell Wrap & Reading Lamps (y=2..15)
    for sx1, sx2, is_left in twin_spans:
        # Walnut shell border framing backrest
        cv.fill_rect(sx1, 2, sx2, 15, dw[0])
        cv.hline(sx1 + 1, sx2 - 1, 2, cd[5])  # 1px warm wood shell top rim
        cv.vline(sx1, 3, 14, wd[4])
        cv.vline(sx2, 3, 14, wd[2])

        # Plush burgundy-wine velour backrest (y=3..14)
        cv.fill_rect(sx1 + 1, 3, sx2 - 1, 14, mp[2])
        cv.fill_rect(sx1 + 3, 4, sx2 - 3, 14, mp[3])
        # Golden piping & diamond brocade weave pattern on burgundy backrest
        cv.vline(sx1 + 2, 4, 14, yl[3])
        cv.vline(sx2 - 2, 4, 14, yl[2])
        for gy in (9, 12):
            for gx in range(sx1 + 5, sx2 - 4, 4):
                cv.set(gx, gy, yl[4])
                cv.set(gx + 2, gy + 1, mp[4])

        # Plush Cream-and-Gold Winged Headrest Pillow (y=3..8)
        cv.fill_rect(sx1 + 4, 3, sx2 - 4, 8, cr[5])
        cv.hline(sx1 + 4, sx2 - 4, 3, cr[6])  # 3/4 top edge of pillow
        cv.hline(sx1 + 4, sx2 - 4, 7, yl[4])  # gold embroidered trim band
        cv.hline(sx1 + 4, sx2 - 4, 8, mp[1])  # pillow drop shadow

        # Built-in Flexible Hooded Warm LED Reading Lamp on outer wing (y=4..7)
        lx = sx1 - 1 if is_left else sx2 - 1
        cv.fill_rect(lx, 4, lx + 2, 7, sl[1])
        cv.set(lx + 1, 4, sl[5])
        cv.set(lx + 1, 5, wh[6])              # bright glowing LED bulb core
        cv.set(lx + 1, 6, yl[5])              # warm golden reading beam
        # Warm light spill on adjacent headrest shoulder
        spill_x = sx1 + 2 if is_left else sx2 - 2
        cv.set(spill_x, 6, yl[4])
        cv.set(spill_x, 7, ak[5])

    # Deep 3/4 Wide Burgundy Velour Seat Cushions (y=14..22 -> 8px deep 3/4 plane!)
    for sx1, sx2, _ in twin_spans:
        cv.fill_rect(sx1, 14, sx2, 24, dw[0])
        cv.fill_rect(sx1 + 1, 15, sx2 - 1, 21, mp[3])
        cv.hline(sx1 + 1, sx2 - 1, 15, mp[1])  # deep lumbar crease
        cv.fill_rect(sx1 + 3, 16, sx2 - 3, 20, mp[4])
        # Gold piping seams & tufted luxury stitching
        cv.vline(sx1 + 2, 16, 21, yl[3])
        cv.vline(sx2 - 2, 16, 21, yl[3])
        for gx in range(sx1 + 6, sx2 - 5, 4):
            cv.set(gx, 18, yl[4])
            cv.set(gx + 1, 17, br[5])
        # Crisp 1px front lip of plush burgundy cushion + 2px front bolster
        cv.hline(sx1 + 1, sx2 - 1, 21, ak[5])
        cv.hline(sx1 + 1, sx2 - 1, 22, mp[2])
        cv.hline(sx1 + 1, sx2 - 1, 23, dw[2])

    # Wide Luxurious Walnut & Gold Center Console Armrest (x=28..35, y=12..25)
    cv.fill_rect(28, 12, 35, 25, dw[0])
    # 7px 3/4 polished walnut console top (y=13..19)
    cv.fill_rect(29, 13, 34, 19, wd[4])
    cv.vline(29, 13, 19, cd[4])
    cv.hline(29, 34, 19, cd[5])  # crisp front wood bevel
    # Gold cocktail cup ring & power/recline control switch plate on console
    cv.fill_rect(30, 14, 33, 15, dw[2])
    cv.set(31, 14, yl[5])
    cv.set(32, 15, yl[4])
    cv.hline(30, 33, 17, yl[4])  # brass power/heater control buttons
    # Front wood console panel (y=20..24) with golden trim line
    cv.fill_rect(29, 20, 34, 24, wd[2])
    cv.hline(29, 34, 21, yl[3])

    # Outer Wide Sculpted Walnut-and-Leather Side Armrests (x=3..6 and x=57..60, y=12..25)
    for ax, is_left in ((3, True), (57, False)):
        cv.fill_rect(ax, 12, ax + 3, 25, dw[0])
        cv.fill_rect(ax + 1, 13, ax + 2, 19, wd[4])
        cv.hline(ax + 1, ax + 2, 19, cd[5])
        cv.fill_rect(ax + 1, 20, ax + 2, 24, wd[2])
        if is_left:
            # Signature Green Car Four-Leaf Clover golden-green emblem on outer shell!
            cv.fill_rect(ax + 1, 21, ax + 2, 22, gn[4])
            cv.set(ax + 1, 21, yl[5])

    # Upholstered Flip-Down Footrests protruding forward below each twin seat (y=24..29)
    for fx1, fx2 in ((9, 25), (38, 54)):
        # Chrome side struts holding footrest
        cv.vline(fx1 + 1, 23, 26, sl[5])
        cv.vline(fx2 - 1, 23, 26, sl[4])
        # 3/4 angled burgundy carpeted footrest pad with gold front trim
        cv.fill_rect(fx1, 25, fx2, 29, dw[0])
        cv.fill_rect(fx1 + 1, 25, fx2 - 1, 27, mp[3])
        cv.hline(fx1 + 2, fx2 - 2, 26, mp[4])
        cv.hline(fx1 + 1, fx2 - 1, 28, yl[4])  # brass/gold scuff trim bar

    cv.save("jp-j15-green-car-seat")


# ---------------------------------------------------------------------------
# 3. jp-j15-shinkansen-cart (3x2 = 48x32, Class B)
#    Gleaming aluminum Japanese express-train aisle refreshment cart stacked
#    with hot coffee pot, vanilla ice cream cups and ekiben boxes.
# ---------------------------------------------------------------------------
def gen_shinkansen_cart() -> None:
    cv = Canvas(48, 32)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    pk = P["pink"]
    cd = P["cedar"]
    cr = P["cream"]
    wd = P["wood"]
    ap = P["asphalt"]

    # Ground contact shadow under trolley & casters
    cv.fill_rect(7, 28, 42, 30, ap[1])

    # 4 Heavy-Duty Swivel Caster Wheels (y=26..30)
    for wx in (10, 16, 31, 37):
        cv.fill_rect(wx, 27, wx + 2, 30, ku[0])
        cv.set(wx + 1, 28, ku[3])
        cv.hline(wx, wx + 2, 27, sl[5])  # chrome caster fork

    # Tubular Stainless Push Handles on Left (x=3..7) & Right (x=40..43)
    # Left push handle bar (3/4 loop)
    cv.fill_rect(3, 10, 7, 15, sl[1])
    cv.hline(4, 7, 10, sl[6])
    cv.vline(4, 10, 14, wh[6])
    cv.hline(4, 7, 14, sl[4])
    # Dark grey rubber bumper corner guards at lower chassis corners
    cv.fill_rect(6, 24, 8, 26, ku[2])
    cv.fill_rect(39, 24, 41, 26, ku[2])
    # Right secondary grab bar
    cv.fill_rect(40, 11, 43, 14, sl[1])
    cv.hline(40, 42, 11, sl[5])
    cv.vline(42, 11, 13, sl[4])

    # Main Gleaming Brushed-Aluminum Trolley Body (x=7..40, y=10..27)
    cv.fill_rect(7, 10, 40, 27, sl[0])

    # 6px Deep 3/4 Top Recessed Serving Tray Deck (x=8..39, y=10..15 + y=16 crisp chrome rim)
    cv.fill_rect(8, 10, 39, 15, sl[4])
    cv.hline(8, 39, 10, sl[6])           # back raised guard rail
    cv.fill_rect(9, 11, 38, 14, cw[4])   # gleaming brushed tray floor
    cv.hline(8, 39, 15, wh[6])           # bright 1px front tray lip
    cv.hline(8, 39, 16, sl[2])           # 1px under-lip bevel shadow

    # --- Top-Deck Refreshments (y=2..14) ---
    # 1) Hot Coffee Thermal Carafe Pot (left, x=9..16, y=3..14)
    cv.fill_rect(10, 4, 15, 14, ku[0])
    # Black insulated handle sticking out left (x=8..10, y=6..10)
    cv.hline(8, 10, 6, ku[2])
    cv.vline(8, 6, 10, ku[1])
    cv.hline(8, 10, 10, ku[1])
    # Pouring spout lip on right (x=16, y=5) & thumb lever on top (y=3)
    cv.set(12, 3, ku[2])
    cv.set(13, 3, og[4])                 # orange hot-coffee brew tag button
    cv.set(16, 5, ku[2])
    # Elliptical dark top lid + brushed stainless carafe cylinder + hot orange collar
    cv.hline(11, 14, 4, ku[3])
    cv.hline(11, 14, 5, og[4])           # hot coffee orange neck band
    cv.fill_rect(11, 6, 14, 13, sl[5])
    cv.vline(11, 6, 13, wh[6])           # bright vertical chrome specular glint
    cv.vline(14, 6, 13, sl[3])
    cv.hline(11, 14, 11, rd[4])          # red "HOT COFFEE" label band

    # 2) Iconic Shinkansen Rock-Hard Vanilla Ice Cream Cups! (center, x=18..27, y=7..14)
    # Chilled blue dry-ice tray box holding stacked round ice cream cups
    cv.fill_rect(18, 11, 27, 14, bl[1])
    cv.fill_rect(19, 12, 26, 13, bl[4])
    # Left cup stack (2 stacked vanilla cups: x=18..22, y=7..12)
    cv.fill_rect(18, 7, 22, 12, cw[1])
    cv.hline(19, 21, 7, cr[6])           # cream lid top ellipse
    cv.hline(19, 21, 8, yl[5])           # gold rim on vanilla lid
    cv.hline(19, 21, 9, wh[6])
    cv.hline(19, 21, 10, bl[4])          # classic blue/gold vanilla cup stripe
    cv.hline(19, 21, 11, wh[5])
    # Right cup (strawberry/vanilla twin cup: x=23..27, y=8..12)
    cv.fill_rect(23, 8, 27, 12, cw[1])
    cv.hline(24, 26, 8, cr[6])
    cv.hline(24, 26, 9, pk[4])           # sakura/strawberry pink lid stripe
    cv.hline(24, 26, 10, wh[6])
    cv.hline(24, 26, 11, yl[4])

    # 3) Stacked Regional Ekiben Bento Boxes (right, x=28..38, y=5..14)
    # Bottom ekiben box (x=28..38, y=10..14)
    cv.fill_rect(28, 10, 38, 14, wd[1])
    cv.fill_rect(29, 10, 37, 12, cd[5])  # wooden box 3/4 top
    cv.hline(29, 37, 13, cd[4])          # wooden box front side
    cv.fill_rect(32, 10, 34, 13, gn[4])  # green paper obi belly wrapper
    # Upper stacked ekiben box (x=29..37, y=5..10)
    cv.fill_rect(29, 5, 37, 10, wd[1])
    cv.fill_rect(30, 6, 36, 8, cr[6])    # crisp white/cream bento wrap 3/4 top
    cv.hline(30, 36, 9, cr[4])           # front edge
    # Red & gold traditional bento label + cross string
    cv.fill_rect(32, 6, 34, 9, rd[4])
    cv.set(33, 7, yl[5])

    # --- Front Brushed-Aluminum Cart Body & Open Drink Niche (y=17..26) ---
    cv.fill_rect(8, 17, 39, 26, sl[5])
    cv.vline(8, 17, 26, cw[5])           # sunlit left aluminum corner
    cv.fill_rect(36, 17, 39, 26, sl[3])  # shaded right corner
    # Sleek Shinkansen royal-blue & teal livery stripe along upper front skirt
    cv.hline(9, 38, 17, bl[3])
    cv.hline(9, 38, 18, tl[4])

    # Open Middle Shelf Niche (x=10..26, y=19..25) holding bottled green tea & snacks
    cv.fill_rect(10, 19, 26, 25, ku[1])
    cv.hline(11, 25, 25, sl[4])          # chrome shelf lip
    # 3 Green Tea PET bottles (x=11..19)
    for bx, cap_c in ((11, wh[6]), (14, og[4]), (17, gn[5])):
        cv.set(bx + 1, 20, cap_c)
        cv.fill_rect(bx, 21, bx + 1, 24, gn[3])
        cv.set(bx, 22, gn[5])
    # Snack bags / rice cracker packs (x=20..25)
    cv.fill_rect(20, 21, 22, 24, yl[4])
    cv.set(21, 22, rd[4])
    cv.fill_rect(23, 21, 25, 24, og[4])
    cv.set(24, 22, wh[6])

    # Right Lower Insulated Drawer Door (x=28..36, y=19..25)
    cv.stroke_rect(28, 19, 36, 25, sl[3])
    cv.fill_rect(29, 20, 35, 24, cw[4])
    cv.hline(31, 33, 21, sl[2])          # recessed drawer latch handle

    cv.save("jp-j15-shinkansen-cart")


# ---------------------------------------------------------------------------
# 4. jp-j15-ekiben-shop-cnt (4x3 = 64x48, Class A)
#    Unmanned warm-lit Japanese station concourse ekiben bento shop counter
#    showcasing colorful regional wooden lunchboxes and tea bottles. NO people.
# ---------------------------------------------------------------------------
def gen_ekiben_shop_cnt() -> None:
    cv = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    rd = P["red"]
    ak = P["aka"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    fl = P["foliage"]
    pk = P["pink"]
    gl = P["glass"]
    sl = P["steel"]
    ku = P["kuro"]
    br = P["brick"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(4, 44, 62, 46, ap[1])
    cv.hline(6, 61, 47, ap[1])

    # Outer Wooden Kiosk Booth Posts & Back Wall (x=2..61, y=2..45)
    # Class A 6px Deep 3/4 Warm Hinoki/Cedar Canopy Roof Top (x=2..61, y=2..8)
    cv.fill_rect(2, 2, 61, 9, dw[0])
    cv.fill_rect(3, 3, 60, 7, cd[4])
    cv.hline(3, 59, 3, cd[5])
    # Subtle cedar roof plank seams & wood grain
    cv.hline(3, 60, 5, wd[4])
    for rx in range(10, 58, 12):
        cv.vline(rx, 3, 7, cd[3])
        cv.set(rx + 3, 4, cd[5])
    cv.hline(3, 60, 8, cd[6])            # crisp 1px front eave lip highlight
    cv.hline(3, 60, 9, dw[1])            # 1px eave shadow

    # Left & Right Vertical Cedar Pillars (x=3..5 and x=58..60, y=9..23)
    cv.fill_rect(3, 9, 5, 23, wd[3])
    cv.vline(3, 9, 23, cd[4])
    cv.vline(5, 9, 23, dw[1])
    cv.fill_rect(58, 9, 60, 23, wd[2])
    cv.vline(58, 9, 23, wd[4])
    cv.vline(60, 9, 23, dw[0])

    # Unmanned Warm-Lit Shop Interior Back Wall (x=6..57, y=10..23) — ZERO people!
    cv.fill_rect(6, 10, 57, 23, dw[2])
    # Warm golden ceiling cove lighting inside unmanned booth
    cv.hline(6, 57, 15, yl[4])
    cv.fill_rect(6, 16, 57, 22, wd[2])

    # Back Wall Wooden Stock Shelves (x=8..44, y=17..22) with ceramic kamameshi pots & bento stacks
    cv.hline(8, 44, 20, cd[4])
    # Stacked wooden ekiben crates on back left shelf
    for bx in (9, 15, 21):
        cv.fill_rect(bx, 17, bx + 4, 19, cd[5])
        cv.hline(bx + 1, bx + 3, 18, rd[4])
    # Famous峠の釜めし (ceramic kamameshi bento pots) & Daruma red bento on back center shelf!
    for kx in (28, 33):
        cv.fill_rect(kx, 17, kx + 3, 19, br[4])
        cv.hline(kx, kx + 3, 17, cd[6])  # wooden pot lid
    cv.fill_rect(39, 17, 42, 19, rd[4])  # red Daruma bento mold
    cv.set(40, 18, cr[6])

    # Unmanned Compact POS Touch Register on Right Back Shelf (x=47..55, y=17..22)
    cv.fill_rect(48, 17, 54, 22, ku[1])
    cv.fill_rect(49, 18, 53, 20, gl[5])  # glowing unmanned self/POS screen
    cv.hline(50, 52, 19, wh[6])

    # Traditional Split Indigo Noren Curtain & Glowing Menu Plaques (y=10..15)
    # 4 Indigo Noren panels across x=7..45
    for nx in (7, 17, 27, 37):
        cv.fill_rect(nx, 10, nx + 8, 15, nv[2])
        cv.hline(nx, nx + 8, 10, nv[1])
        cv.hline(nx, nx + 8, 14, nv[3])
        # Crisp white crest / kanji strokes ("駅" "弁" "名" "物")
        cv.stroke_rect(nx + 2, 11, nx + 6, 13, wh[6])
        cv.set(nx + 4, 12, nv[2])
    # Glowing Warm Lantern / Menu Sign Box on upper right (x=47..56, y=10..15)
    cv.fill_rect(47, 10, 56, 15, rd[2])
    cv.fill_rect(48, 11, 55, 14, cr[6])
    cv.hline(49, 54, 12, rd[4])
    cv.hline(49, 53, 13, ku[1])

    # --- Main Lower Showcase Counter (x=2..61, y=22..45, Class A) ---
    cv.fill_rect(2, 22, 61, 45, dw[0])

    # 7px Deep 3/4 Hinoki Counter & Glass Showcase Top Plane (y=23..28 + y=29 bright front lip!)
    # Left & center glass-topped bento showcase top (x=3..45, y=23..28)
    cv.fill_rect(3, 23, 60, 28, cd[4])
    cv.hline(3, 60, 23, cd[5])
    # Tempered glass top window panel (x=5..44, y=24..27) looking down at top bento row
    cv.fill_rect(5, 24, 44, 27, gl[2])
    # Top-down view of bento boxes glowing beneath glass top + diagonal glass sheen
    for bx, col_a, col_b in ((7, cd[5], rd[4]), (14, cr[6], og[4]), (21, cd[5], gn[4]), (28, pk[4], wh[6]), (35, yl[5], rd[3])):
        cv.fill_rect(bx, 25, bx + 5, 27, col_a)
        cv.fill_rect(bx + 2, 25, bx + 3, 27, col_b)
    # Crisp white diagonal glass reflection streaks on top glass
    cv.hline(9, 12, 24, gl[6])
    cv.hline(25, 28, 24, wh[6])
    cv.hline(39, 41, 25, gl[6])

    # Right Hinoki Checkout Counter Top (x=46..59, y=23..28): disposable chopsticks stand & blue cash tray
    cv.fill_rect(47, 21, 50, 26, wd[2])  # wooden chopstick holder box
    cv.hline(48, 49, 20, cr[6])          # waribashi paper-wrapped chopsticks tips sticking up
    cv.hline(48, 49, 21, wh[6])
    cv.fill_rect(52, 25, 57, 27, bl[3])  # blue Japanese coin tray
    cv.hline(53, 56, 26, bl[4])

    # Crisp 1px front counter edge highlight (y=29) + 1px overhang shadow (y=30)
    cv.hline(3, 60, 29, cd[6])
    cv.hline(3, 60, 30, dw[1])

    # --- Front Vertical Warm-Lit Glass Display Showcase (x=5..44, y=31..41) ---
    cv.fill_rect(5, 31, 44, 41, wd[1])
    # Warm golden interior showcase chamber
    cv.fill_rect(6, 31, 43, 40, cr[4])
    cv.hline(6, 43, 31, yl[5])           # warm LED strip light under counter lip!

    # Upper Showcase Shelf (y=32..35): Colorful Regional Wooden Ekiben Boxes
    cv.hline(6, 43, 35, sl[5])           # gleaming stainless shelf bar
    ekiben_upper = [
        (7, cd[5], rd[4]),   # Salmon & Ikura wooden bento
        (13, cr[6], pk[4]),  # Sakura Tai-meshi bento
        (19, cd[4], yl[5]),  # Gyutan / Tamago bento
        (25, fl[4], wh[6]),  # Sasa-zushi bamboo-leaf wrapped bento
        (31, rd[4], yl[4]),  # Crab / Wagyu red lacquer bento
    ]
    for bx, box_c, band_c in ekiben_upper:
        cv.fill_rect(bx, 32, bx + 4, 34, box_c)
        cv.vline(bx + 2, 32, 34, band_c)
        cv.set(bx + 1, 35, wh[6])        # tiny white price tag on shelf!

    # Upper Shelf Right End (x=37..42): Chilled Green Tea PET bottles
    for tx, cap_c in ((37, gn[5]), (39, wh[6]), (41, og[4])):
        cv.set(tx, 32, cap_c)
        cv.vline(tx, 33, 34, gn[3])

    # Lower Showcase Shelf (y=36..40): More Ekiben Boxes + Traditional Poly Tea Pots
    cv.hline(6, 43, 40, sl[4])
    ekiben_lower = [
        (7, cr[6], nv[3]),
        (13, cd[5], og[4]),
        (19, wh[6], rd[4]),
        (25, cd[4], gn[4]),
    ]
    for bx, box_c, band_c in ekiben_lower:
        cv.fill_rect(bx, 37, bx + 4, 39, box_c)
        cv.hline(bx + 1, bx + 3, 38, band_c)
        cv.set(bx + 3, 40, wh[6])        # price tag
    # Nostalgic green tea bottles & hot orange-cap tea bottles (x=31..42, y=37..39)
    for tx in (31, 34, 37, 40):
        cv.set(tx, 37, og[4] if tx >= 37 else gn[5])
        cv.fill_rect(tx, 38, tx + 1, 39, fl[3] if tx < 37 else og[3])

    # Subtle diagonal glass sheen over front display window
    cv.set(11, 32, wh[6])
    cv.set(10, 33, wh[6])
    cv.set(29, 36, wh[6])
    cv.set(28, 37, wh[6])

    # Lower Cedar Slat Skirting (x=3..45, y=42..43) & Right Hinoki Emblem Panel (x=45..60, y=31..43)
    cv.fill_rect(3, 42, 60, 43, cd[3])
    for sx in range(4, 45, 2):
        cv.vline(sx, 42, 43, wd[3])

    # Right Solid Cedar Panel (x=45..60, y=31..43) with Traditional Circular Red "駅弁" Crest
    cv.fill_rect(45, 31, 60, 43, cd[4])
    cv.vline(45, 31, 43, wd[3])
    cv.vline(60, 31, 43, wd[2])
    for sx in range(47, 59, 3):
        cv.vline(sx, 31, 43, cd[3])
    # Red circular seal plaque on right front
    cv.fill_ellipse(52.5, 37.0, 4.2, 4.2, rd[3])
    cv.fill_ellipse(52.5, 37.0, 3.2, 3.2, rd[4])
    cv.stroke_rect(51, 35, 54, 39, wh[6])
    cv.hline(51, 54, 37, wh[6])

    # Recessed dark kickplate at y=44
    cv.hline(4, 59, 44, dw[1])

    cv.save("jp-j15-ekiben-shop-cnt")


# ---------------------------------------------------------------------------
# 5. jp-j15-sleeper-bunk-2 (4x3 = 64x48, Class A)
#    Cozy wood-paneled Japanese sleeper-train private berth cabin with crisp
#    white-sheeted twin bunks, tiny ladder and reading light. NO people.
# ---------------------------------------------------------------------------
def gen_sleeper_bunk_2() -> None:
    cv = Canvas(64, 48)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    fw = P["floorwood"]
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    ch = P["cha"]
    nv = P["navy"]
    gl = P["glass"]
    yl = P["yellow"]
    og = P["orange"]
    sl = P["steel"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(5, 45, 61, 46, ap[1])
    cv.hline(7, 60, 47, ap[1])

    # Outer Cabin Wood Partition Module (x=3..60, y=2..45, Class A)
    cv.fill_rect(3, 2, 60, 45, dw[0])

    # Class A 6px Deep 3/4 Warm Cherry/Walnut Cabin Ceiling Slab (x=4..59, y=3..7 + y=8 front lip)
    cv.fill_rect(4, 3, 59, 7, wd[4])
    cv.hline(4, 58, 3, cd[4])
    cv.hline(4, 59, 5, wd[3])            # ceiling panel seam
    for gx in (12, 24, 38, 50):
        cv.set(gx, 4, cd[4])
        cv.set(gx + 1, 6, wd[5])
    cv.hline(4, 59, 8, cd[5])            # crisp 1px front lip highlight
    cv.hline(8, 55, 9, dw[1])            # 1px interior ceiling overhang shadow

    # Left & Right Wood-Paneled Cabin Bulkhead Side Walls (x=4..8 and x=55..59, y=8..44)
    cv.fill_rect(4, 8, 8, 44, wd[3])
    cv.vline(4, 8, 44, cd[4])            # outer sunlit left wood edge
    cv.vline(8, 9, 44, dw[2])            # inner bulkhead corner
    cv.fill_rect(55, 8, 59, 44, wd[2])
    cv.vline(55, 9, 44, wd[4])           # inner right bulkhead face catching cabin light
    cv.vline(59, 8, 44, dw[1])

    # Cozy Honey-Cedar Interior Back Wall (x=9..54, y=10..42)
    cv.fill_rect(9, 10, 54, 42, wd[2])
    for px in range(13, 53, 6):
        cv.vline(px, 10, 40, dw[2])      # vertical wood wall panel grooves

    # Night Sleeper-Train Panoramic Window on Upper Back Wall (x=24..48, y=10..16)
    cv.fill_rect(24, 10, 48, 16, sl[2])
    cv.fill_rect(25, 11, 47, 15, nv[0])  # deep starry night sky outside train
    cv.hline(25, 47, 11, cr[4])          # pull-down cream roller blind top edge
    cv.hline(25, 47, 14, nv[1])
    # Passing distant golden town/station lights & crescent reflection outside window
    for lx, ly, lc in ((28, 13, yl[5]), (31, 14, og[4]), (37, 13, wh[6]), (42, 14, yl[4]), (45, 13, gl[5])):
        cv.set(lx, ly, lc)

    # Lower Berth Small Night Window (x=24..48, y=27..32)
    cv.fill_rect(24, 27, 48, 32, sl[2])
    cv.fill_rect(25, 28, 47, 31, nv[0])
    cv.hline(25, 47, 28, cr[4])          # cream blind edge
    for lx, lc in ((29, yl[4]), (35, og[4]), (43, yl[5])):
        cv.set(lx, 30, lc)

    # --- Warm Glowing Amber Reading Lights (Upper at y=11..13, Lower at y=27..29, x=11..14) ---
    for ly in (11, 27):
        # Warm halo glow on wood paneling around sconce
        cv.fill_rect(10, ly - 1, 16, ly + 3, fw[3])
        # Brushed brass/steel sconce hood & bright warm bulb
        cv.fill_rect(11, ly, 14, ly + 1, sl[4])
        cv.hline(12, 13, ly + 1, wh[6])
        cv.hline(11, 14, ly + 2, yl[5])
        cv.hline(12, 13, ly + 3, og[4])

    #Small coat hook & bedside digital clock/switch panel next to reading lights
    cv.fill_rect(18, 12, 20, 13, ku[1])
    cv.set(19, 12, yl[5])
    cv.fill_rect(18, 28, 20, 29, ku[1])
    cv.set(19, 28, yl[5])

    # --- UPPER BUNK (x=8..55, y=16..25) ---
    # Deep 3/4 Crisp White-Sheeted Mattress Surface (y=17..21 -> 5px + pillow/frame = 7px 3/4 bed!)
    cv.fill_rect(9, 16, 54, 25, dw[1])
    cv.fill_rect(9, 17, 54, 21, wh[6])
    cv.hline(9, 54, 17, cw[4])           # back edge tucked against wall
    cv.hline(9, 54, 21, cw[5])           # front mattress sheet crease
    # Plump Crisp White Pillow at left head of upper bunk (x=10..19, y=15..19)
    cv.fill_rect(10, 15, 19, 19, cw[3])
    cv.fill_rect(11, 15, 18, 18, wh[6])
    cv.hline(11, 18, 18, cw[4])
    # Folded Warm Camel-Cedar Sunrise Express Blanket at foot of upper bunk (x=42..53, y=17..21)
    cv.fill_rect(42, 17, 53, 21, ch[4])
    cv.vline(42, 17, 21, ch[6])          # crisp folded blanket edge
    cv.hline(43, 53, 18, ch[5])
    cv.hline(43, 53, 20, ch[3])
    # Brushed-Aluminum Upper Bunk Fall-Guard Rail (x=18..33, y=15..17)
    cv.hline(19, 33, 15, sl[6])
    cv.vline(19, 15, 17, sl[4])
    cv.vline(33, 15, 17, sl[4])
    # Wooden Upper Bunk Front Fascia Board (y=22..24) + underside shadow (y=25)
    cv.hline(9, 54, 22, cd[5])           # bright top bevel of wood bunk rail
    cv.fill_rect(9, 23, 54, 24, wd[4])
    cv.hline(9, 54, 25, dw[0])

    # --- LOWER BUNK (x=8..55, y=33..44) ---
    cv.fill_rect(9, 33, 54, 44, dw[0])
    # 7px Deep 3/4 Crisp White-Sheeted Lower Bed Plane (y=33..39)
    cv.fill_rect(9, 33, 54, 39, wh[6])
    cv.hline(9, 54, 33, cw[4])
    # Soft duvet fold lines on crisp white sheets
    cv.vline(24, 34, 38, cw[4])
    cv.hline(9, 54, 39, cw[5])
    # Plump White Pillow at left head of lower bunk (x=10..19, y=31..36)
    cv.fill_rect(10, 31, 19, 36, cw[3])
    cv.fill_rect(11, 31, 18, 35, wh[6])
    cv.hline(11, 18, 35, cw[4])
    # Folded Warm Camel-Cedar Throw Blanket at foot of lower bunk (x=42..53, y=33..39)
    cv.fill_rect(42, 33, 53, 39, ch[4])
    cv.vline(42, 33, 39, ch[6])
    cv.hline(43, 53, 35, ch[5])
    cv.hline(43, 53, 38, ch[3])

    # Wooden Lower Bunk Base Frame & Under-Berth Shoe/Luggage Nook (y=40..44)
    cv.hline(9, 54, 40, cd[5])
    cv.fill_rect(9, 41, 54, 44, wd[3])
    # Recessed under-bunk luggage/slipper alcove (x=13..31, y=42..44)
    cv.fill_rect(13, 42, 31, 44, dw[0])
    # Pair of neat cream cabin slippers tucked in under-berth nook (NO people!)
    cv.fill_rect(16, 43, 18, 44, cr[5])
    cv.fill_rect(20, 43, 22, 44, cr[5])

    # --- TINY ALUMINUM & WOOD BERTH LADDER (x=34..41, y=21..45) ---
    # Cast shadow of ladder onto bunks (shifted 1px right)
    cv.vline(36, 22, 44, dw[1])
    cv.vline(42, 22, 44, dw[1])
    # Top silver hook brackets latching over upper bunk rail (y=21..22)
    cv.fill_rect(34, 21, 35, 22, sl[6])
    cv.fill_rect(40, 21, 41, 22, sl[6])
    # Twin sleek brushed-aluminum ladder stiles (x=34..35 and x=40..41, y=22..45)
    cv.vline(34, 22, 45, sl[6])
    cv.vline(35, 22, 45, sl[4])
    cv.vline(40, 22, 45, sl[6])
    cv.vline(41, 22, 45, sl[4])
    # 5 Crisp Horizontal Ladder Rungs with warm wood/anti-slip treads
    for ry in (25, 29, 33, 37, 41):
        cv.hline(35, 40, ry, wh[6])      # bright rung top edge
        cv.hline(35, 40, ry + 1, sl[3])  # rung front thickness
    # Rubber floor feet at bottom of ladder (y=45)
    cv.fill_rect(34, 45, 35, 45, ku[1])
    cv.fill_rect(40, 45, 41, 45, ku[1])

    cv.save("jp-j15-sleeper-bunk-2")


# ---------------------------------------------------------------------------
# 6. jp-j15-train-washbasin (2x3 = 32x48, Class A)
#    Compact stainless-steel Japanese Shinkansen vestibule washbasin nook with
#    backlit mirror, sensor faucet and folding curtain.
# ---------------------------------------------------------------------------
def gen_train_washbasin() -> None:
    cv = Canvas(32, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    gl = P["glass"]
    nv = P["navy"]
    kw = P["kawara"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(4, 44, 29, 46, ap[1])
    cv.hline(6, 28, 47, ap[1])

    # Outer Compact Shinkansen Vestibule Alcove Shell (x=2..29, y=2..45, Class A)
    cv.fill_rect(2, 2, 29, 45, sl[0])

    # Class A 6px Deep 3/4 Cream-Silver Alcove Header Top Slab (x=3..28, y=3..7 + y=8 front lip)
    cv.fill_rect(3, 3, 28, 7, cw[4])
    cv.hline(3, 27, 3, cw[5])
    cv.hline(5, 26, 5, cw[3])            # subtle roof panel seam
    cv.hline(3, 28, 8, wh[6])            # crisp 1px front bevel highlight
    cv.hline(5, 26, 9, sl[2])            # 1px eave shadow inside nook

    # Left & Right Sleek Cabin Alcove Partition Jambs (x=3..5 and x=26..28, y=8..44)
    cv.fill_rect(3, 8, 5, 44, cw[4])
    cv.vline(3, 8, 44, wh[5])
    cv.vline(5, 9, 44, cw[2])
    cv.fill_rect(26, 8, 28, 44, cw[3])
    cv.vline(28, 8, 44, cw[1])

    # Interior Nook Back Wall (x=6..20, y=10..23)
    cv.fill_rect(6, 10, 20, 23, cw[2])

    # --- Backlit Vanity Mirror (x=7..19, y=10..21) ---
    # Warm-white vertical LED backlight glow strips flanking mirror (x=7 and x=19)
    cv.vline(7, 11, 20, yl[5])
    cv.vline(8, 10, 21, wh[6])
    cv.vline(19, 11, 20, yl[5])
    cv.vline(18, 10, 21, wh[6])
    cv.hline(8, 18, 10, yl[5])           # top halo glow
    # Crisp reflective mirror glass (x=9..17, y=11..20)
    cv.fill_rect(9, 11, 17, 20, gl[4])
    cv.fill_rect(10, 12, 16, 19, gl[5])
    # Diagonal bright mirror specular highlights
    for offset in range(4):
        cv.set(10 + offset, 15 - offset, wh[6])
        cv.set(12 + offset, 18 - offset, gl[6])
    cv.hline(9, 17, 21, sl[4])           # bottom mirror bezel

    # Liquid foaming soap dispenser on left wall (x=6..8, y=19..22) & power outlet on right
    cv.fill_rect(6, 20, 7, 22, wh[5])
    cv.set(7, 19, tl[4])                 # teal soap pump nozzle
    cv.fill_rect(18, 19, 19, 20, sl[5])  # shaver AC socket plate

    # --- Brushed Stainless-Steel Washbasin Counter & Bowl (x=6..21, y=23..32, Class A) ---
    # 7px Deep 3/4 Stainless Counter Deck (y=23..29)
    cv.fill_rect(6, 23, 21, 32, sl[1])
    cv.fill_rect(6, 23, 20, 28, sl[5])
    cv.hline(6, 20, 23, cw[5])
    # Recessed Oval Stainless Sink Basin (cx=13.0, cy=26.0)
    cv.fill_ellipse(13.0, 26.0, 5.0, 2.1, sl[2])
    cv.fill_ellipse(13.0, 26.3, 4.0, 1.5, sl[3])
    cv.set(13, 26, ku[1])                # center drain
    cv.hline(11, 12, 25, gl[6])          # water/steel rim sheen

    # Chrome Automatic Sensor Faucet (x=12..14, y=20..24)
    cv.fill_rect(12, 21, 14, 23, sl[5])
    cv.vline(13, 20, 23, wh[6])
    cv.set(13, 23, rd[4])                # red infrared sensor eye!
    cv.set(13, 24, gl[6])                # tiny water droplet glint

    # Crisp 1px front stainless counter lip (y=29) + curved front fascia apron (y=30..32)
    cv.hline(6, 20, 29, wh[6])
    cv.fill_rect(6, 30, 20, 32, sl[4])
    cv.hline(6, 20, 32, sl[2])

    # Lower Curved Cream-Grey Modesty Cabinet & Tissue Trash Flap (x=6..20, y=33..43)
    cv.fill_rect(6, 33, 20, 43, cw[3])
    cv.vline(6, 33, 43, cw[4])
    # Stainless paper-towel waste chute door (x=9..16, y=35..39)
    cv.stroke_rect(9, 35, 16, 39, sl[3])
    cv.fill_rect(10, 36, 15, 38, sl[5])
    cv.hline(11, 14, 36, sl[2])          # push-flap seam
    # Recessed dark toe-kick space (y=44)
    cv.hline(6, 20, 44, ku[1])

    # --- Gathered Pleated Folding Privacy Curtain on Right Side (x=20..26, y=9..44) ---
    # Overhead silver curtain rail track (x=6..26, y=9)
    cv.hline(6, 26, 9, sl[5])
    for rx in (20, 22, 24, 26):
        cv.set(rx, 9, wh[6])             # curtain glide hooks
    # Accordion-pleated slate-indigo Shinkansen vestibule curtain (x=20..26, y=10..43)
    pleat_cols = [kw[5], kw[3], kw[6], kw[2], kw[5], kw[3], kw[1]]
    for dx, pc in enumerate(pleat_cols):
        px = 20 + dx
        # Slight cinch inward around tie-back strap at y=26..27
        if dx == 0:
            cv.vline(px, 10, 24, kw[2])
            cv.vline(px, 29, 43, kw[2])
        else:
            cv.vline(px, 10, 43, pc)
    # Neat cream fabric tie-back strap cinching the pleated curtain at waist height (y=26..27)
    cv.fill_rect(21, 26, 26, 27, cr[5])
    cv.hline(21, 26, 26, cr[6])
    cv.set(22, 27, sl[5])                # snap button on strap
    # Bottom curtain hem shadow
    cv.hline(20, 26, 43, nv[1])

    cv.save("jp-j15-train-washbasin")


# ---------------------------------------------------------------------------
# 7. jp-j15-shinkansen-door (4x3 = 64x48, Class A)
#    Clean cream-and-grey Japanese bullet-train interior sliding automatic
#    cabin door crowned by a scrolling orange LED station ticker.
# ---------------------------------------------------------------------------
def gen_shinkansen_door() -> None:
    cv = Canvas(64, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    cr = P["cream"]
    sl = P["steel"]
    gl = P["glass"]
    ku = P["kuro"]
    og = P["orange"]
    yl = P["yellow"]
    gn = P["green"]
    bl = P["blue"]
    rd = P["red"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(5, 45, 60, 46, ap[1])
    cv.hline(7, 59, 47, ap[1])

    # Main Shinkansen Interior Cabin Bulkhead Partition (x=3..60, y=2..45, Class A)
    cv.fill_rect(3, 2, 60, 45, sl[0])

    # Class A 6px Deep 3/4 Cream-Silver Bulkhead Top Plane (x=4..59, y=3..7 + y=8 front lip)
    cv.fill_rect(4, 3, 59, 7, cw[4])
    cv.hline(4, 58, 3, cw[5])
    cv.hline(4, 59, 5, cw[3])            # acoustic bulkhead seam
    cv.hline(4, 59, 8, wh[6])            # crisp 1px front bevel highlight
    cv.hline(4, 59, 9, cw[2])            # upper crown transition

    # Upper Cream Header Crown across full bulkhead (x=4..59, y=9..16)
    cv.fill_rect(4, 9, 59, 16, cr[6])
    cv.vline(4, 9, 44, wh[6])            # left sunlit edge
    cv.vline(59, 9, 44, cw[2])           # right shaded edge

    # --- Scrolling Orange LED Station Ticker Display (x=13..50, y=10..15) ---
    cv.fill_rect(13, 10, 50, 15, sl[2])  # silver-grey metallic bezel
    cv.fill_rect(14, 11, 49, 14, ku[0])  # deep dark LED matrix screen
    # Left Car-Number Indicator Box ("7号車" / Reserved Green badge: x=14..19, y=11..14)
    cv.fill_rect(14, 11, 18, 14, bl[2])
    cv.set(16, 12, wh[6])
    cv.set(16, 13, wh[6])
    cv.set(15, 12, gn[4])
    # Glowing Scrolling Orange-Amber LED Station Ticker Characters! (x=20..48, y=11..13)
    # Crisp dot-matrix Japanese kanji/romaji pixel clusters ("次は 東京 TOKYO ->")
    led_amber_px = [
        (21, 12), (22, 11), (22, 12), (22, 13), (23, 13),
        (25, 11), (26, 11), (25, 12), (26, 13),
        (29, 11), (30, 11), (31, 11), (30, 12), (29, 13), (30, 13), (31, 13),
        (33, 11), (34, 11), (35, 11), (34, 12), (33, 13), (35, 13),
        (38, 11), (39, 11), (38, 12), (38, 13),
        (41, 12), (42, 11), (42, 13), (43, 12),
        (45, 12), (46, 12), (47, 11), (47, 12), (47, 13), (48, 12),
    ]
    for lx, ly in led_amber_px:
        cv.set(lx, ly, og[4])
    # Brightest hot yellow-orange core pixels on key strokes for authentic LED glow!
    for lx, ly in ((22, 12), (30, 12), (34, 12), (42, 11), (47, 12)):
        cv.set(lx, ly, yl[5])

    # Flanking Cabin Pictograms on Header (Left: Red No-Smoking badge x=7..10, Right: Blue Wi-Fi badge x=53..56)
    cv.fill_rect(7, 11, 10, 14, rd[4])
    cv.hline(8, 9, 12, wh[6])
    cv.fill_rect(53, 11, 56, 14, bl[3])
    cv.hline(54, 55, 12, wh[6])
    cv.set(54, 13, gl[6])

    # Structural Horizontal Aluminum Trim Bar under Ticker Header (y=16)
    cv.hline(4, 59, 16, sl[4])

    # --- Left & Right Cream-and-Grey Cabin Bulkhead Walls (x=4..20 and x=43..59, y=17..44) ---
    for wx1, wx2 in ((4, 20), (43, 59)):
        # Upper clean warm-cream cabin wall (y=17..29)
        cv.fill_rect(wx1, 17, wx2, 29, cr[5])
        cv.hline(wx1, wx2, 17, wh[6])
        # Brushed aluminum waist trim band (y=30..31)
        cv.hline(wx1, wx2, 30, sl[5])
        cv.hline(wx1, wx2, 31, sl[3])
        # Lower cool-grey protective kick wall (y=32..44)
        cv.fill_rect(wx1, 32, wx2, 44, cw[3])
        cv.hline(wx1, wx2, 44, sl[2])

    # Left Wall Details: Sleek Touch-Door Sensor Switch & Chrome Handrail (x=15..18, y=25..31)
    cv.fill_rect(15, 25, 18, 29, sl[3])
    cv.fill_rect(16, 26, 17, 28, ku[1])
    cv.set(16, 27, gn[4])                # glowing green touch-to-open LED
    # Small emergency/timetable brochure pocket on left wall (x=7..12, y=22..27)
    cv.stroke_rect(7, 22, 12, 27, cw[2])
    cv.fill_rect(8, 21, 11, 23, bl[4])   # train info card sticking out
    cv.hline(8, 11, 24, wh[6])

    # Right Wall Details: Cabin Defibrillator/SOS Plaque & Green Car / Seat Direction Map (x=46..55, y=21..27)
    cv.stroke_rect(46, 21, 55, 27, cw[2])
    cv.fill_rect(47, 22, 54, 26, wh[6])
    cv.fill_rect(48, 23, 50, 25, rd[4])  # AED / SOS red badge
    cv.hline(52, 53, 23, bl[3])
    cv.hline(52, 53, 25, ku[2])

    # --- Center Automatic Sliding Cabin Door (x=21..42, y=17..45) ---
    # Recessed 1px deep doorway jamb frame (x=21..42) for true 3/4 doorway depth
    cv.vline(21, 17, 44, sl[2])
    cv.vline(42, 17, 44, sl[1])
    cv.hline(21, 42, 17, ku[1])          # recessed top automatic track shadow

    # Sleek Brushed Warm-Silver / Grey Sliding Door Leaf (x=22..41, y=18..44)
    cv.fill_rect(22, 18, 41, 44, cw[4])
    cv.vline(22, 18, 44, cw[5])          # lit left edge of door leaf
    cv.fill_rect(38, 18, 41, 44, cw[3])  # subtle right shading
    # Rubber sensor safety edge along left closing jamb (x=22..23)
    cv.vline(23, 18, 44, ku[2])

    # Signature Shinkansen Tall Rounded-Corner Smoked-Glass Viewing Window (x=27..36, y=20..35)
    cv.fill_rect(27, 20, 36, 35, sl[2])
    # Round corners slightly
    cv.set(27, 20, cw[4])
    cv.set(36, 20, cw[4])
    cv.set(27, 35, cw[4])
    cv.set(36, 35, cw[4])
    # Tinted vestibule view through glass + crisp diagonal reflections
    cv.fill_rect(28, 21, 35, 34, gl[1])
    cv.fill_rect(29, 22, 34, 33, gl[2])
    # Subtle vestibule warm light hint inside glass
    cv.fill_rect(30, 23, 33, 27, gl[3])
    # Crisp diagonal glass specular highlight streaks
    for d in range(5):
        cv.set(29 + d, 26 - d, gl[6])
        cv.set(30 + d, 31 - d, wh[6])
    # Frosted white collision-prevention safety dot band across window waist (y=29)
    for dx in range(28, 36, 2):
        cv.set(dx, 29, wh[5])

    # Recessed vertical stainless door pull handle (x=25, y=27..31)
    cv.vline(25, 27, 31, sl[2])
    cv.vline(26, 27, 31, wh[6])

    # Brushed-stainless lower door kickplate (y=39..43) & threshold track (y=44..45)
    cv.fill_rect(24, 39, 41, 43, sl[4])
    cv.hline(24, 41, 39, sl[5])
    cv.hline(21, 42, 44, sl[5])
    cv.hline(21, 42, 45, sl[3])

    cv.save("jp-j15-shinkansen-door")


# ---------------------------------------------------------------------------
# 8. jp-j15-train-luggage-rk (3x3 = 48x48, Class A)
#    Sturdy two-tier stainless Japanese airport-express luggage rack loaded
#    with colorful hard-shell travel suitcases and security straps.
# ---------------------------------------------------------------------------
def gen_train_luggage_rk() -> None:
    cv = Canvas(48, 48)
    sl = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    ku = P["kuro"]
    bl = P["blue"]
    nv = P["navy"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    tl = P["teal"]
    cd = P["cedar"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(5, 44, 45, 46, ap[1])
    cv.hline(7, 44, 47, ap[1])

    # Outer Heavy-Duty Stainless-Steel Rack Frame (x=3..44, y=2..45, Class A)
    # Back structural posts (x=7 and x=40, darker steel for 3/4 depth)
    cv.vline(7, 8, 42, sl[2])
    cv.vline(40, 8, 42, sl[2])
    # Back horizontal crossbars so open stainless frame reads cleanly
    cv.hline(7, 40, 14, sl[2])
    cv.hline(7, 40, 31, sl[2])

    # Lower Stainless Base Platform Deck (x=4..43, y=40..44 -> 4px 3/4 deck + front skirt)
    cv.fill_rect(4, 40, 43, 44, sl[0])
    cv.fill_rect(5, 40, 42, 42, sl[4])
    cv.hline(5, 42, 43, sl[6])           # bright front deck bar
    # Dark non-slip rubber mat strips on bottom deck
    for mx in range(8, 40, 4):
        cv.hline(mx, mx + 1, 41, ku[2])

    # --- LOWER TIER SUITCASES (y=26..42) ---
    # 1) Large Crimson-Red Ribbed Hard-Shell Spinner Suitcase (x=7..22, y=27..42)
    cv.fill_rect(7, 27, 22, 41, rd[0])
    # 4px 3/4 suitcase top surface (y=28..30) with silver telescopic handle & black carry handle
    cv.fill_rect(8, 28, 21, 30, rd[4])
    cv.hline(8, 21, 30, rd[5])           # front bevel of suitcase top
    cv.fill_rect(12, 28, 16, 29, ku[1])  # top carry handle + telescopic grip
    cv.set(13, 28, sl[6])
    cv.set(15, 28, sl[6])
    # Vertical ribbed polycarbonate front shell (y=31..40)
    cv.fill_rect(8, 31, 19, 40, rd[3])
    cv.fill_rect(19, 31, 21, 40, rd[2])  # right side shade
    for rx in (10, 13, 16, 18):
        cv.vline(rx, 31, 40, rd[4])
        cv.vline(rx + 1, 31, 40, rd[2])
    # Dark protective corner bumpers & white NRT/HND airline priority baggage tag!
    cv.fill_rect(8, 31, 9, 32, ku[2])
    cv.fill_rect(20, 31, 21, 32, ku[1])
    cv.fill_rect(16, 29, 18, 32, wh[6])  # crisp white paper luggage tag hanging over front
    cv.set(17, 31, bl[3])
    # 4 tiny spinner wheels (y=41..42)
    for wx in (9, 19):
        cv.fill_rect(wx, 41, wx + 1, 42, ku[1])

    # 2) Large Mint-Teal Hard-Shell Travel Suitcase (x=24..39, y=28..42)
    cv.fill_rect(24, 28, 39, 41, tl[0])
    # 3px 3/4 top surface (y=29..31)
    cv.fill_rect(25, 29, 38, 31, tl[4])
    cv.hline(25, 38, 31, tl[5])
    cv.hline(30, 33, 29, ku[1])          # top handle
    # Ribbed front polycarbonate shell (y=32..40)
    cv.fill_rect(25, 32, 36, 40, tl[3])
    cv.fill_rect(36, 32, 38, 40, tl[2])
    for rx in (27, 30, 33, 35):
        cv.vline(rx, 32, 40, tl[4])
        cv.vline(rx + 1, 32, 40, tl[2])
    # Center vertical zipper & TSA lock seam
    cv.vline(31, 32, 40, ku[2])
    # Spinner wheels
    for wx in (26, 36):
        cv.fill_rect(wx, 41, wx + 1, 42, ku[1])

    # --- MIDDLE STAINLESS SHELF (x=4..43, y=22..26 -> 4px 3/4 shelf plane + front bar) ---
    cv.fill_rect(4, 22, 43, 26, sl[0])
    cv.fill_rect(5, 22, 42, 24, sl[4])
    cv.hline(5, 42, 25, wh[6])           # gleaming 1px front stainless bar
    cv.hline(6, 41, 26, sl[1])           # shelf shadow onto lower suitcases

    # --- UPPER TIER SUITCASES (y=10..23) ---
    # 1) Sky-Blue Carry-On Hard-Shell Case (x=7..18, y=11..23)
    cv.fill_rect(7, 11, 18, 23, bl[0])
    cv.fill_rect(8, 12, 17, 14, bl[4])   # 3px 3/4 top
    cv.hline(8, 17, 14, bl[5])
    cv.hline(11, 14, 12, ku[1])          # carry handle
    cv.fill_rect(8, 15, 16, 22, bl[3])
    cv.vline(17, 15, 22, bl[2])
    for rx in (10, 13, 15):
        cv.vline(rx, 15, 22, bl[4])

    # 2) Golden-Yellow Compact Cabin Case (x=19..29, y=12..23)
    cv.fill_rect(19, 12, 29, 23, yl[0])
    cv.fill_rect(20, 13, 28, 15, yl[4])  # 3px 3/4 top
    cv.hline(20, 28, 15, yl[5])
    cv.hline(23, 25, 13, ku[1])
    cv.fill_rect(20, 16, 27, 22, yl[3])
    cv.vline(28, 16, 22, yl[2])
    for rx in (22, 25):
        cv.vline(rx, 16, 22, yl[4])
    cv.fill_rect(21, 17, 22, 18, rd[4])  # travel sticker

    # 3) Navy & Tan-Leather Overnight Duffel Bag (x=30..40, y=14..23)
    cv.fill_rect(30, 14, 40, 23, nv[0])
    cv.fill_rect(31, 15, 39, 17, nv[4])  # 3px 3/4 top
    cv.fill_rect(31, 18, 39, 22, nv[3])
    # Twin tan-leather buckle straps wrapping bag
    for sx in (33, 37):
        cv.vline(sx, 15, 22, cd[4])
        cv.set(sx, 19, yl[5])            # brass buckle

    # --- CLASS A TOP STAINLESS CANOPY / HEADER SHELF (x=3..44, y=2..9 -> 6px 3/4 top!) ---
    cv.fill_rect(3, 2, 44, 9, sl[0])
    cv.fill_rect(4, 3, 43, 7, sl[5])
    cv.hline(4, 42, 3, cw[5])
    # Airport-Express Blue & White "LUGGAGE / 荷物置場" Sign Plaque on top front header (x=13..34, y=4..7)
    cv.fill_rect(13, 4, 34, 7, bl[2])
    cv.hline(14, 33, 4, bl[4])
    # Crisp white pixel suitcase icon + text bar inside header sign
    cv.fill_rect(15, 5, 18, 6, wh[6])
    cv.set(16, 4, wh[6])
    cv.hline(20, 31, 5, wh[6])
    cv.hline(20, 28, 6, cw[4])
    # Crisp 1px front stainless canopy lip (y=8) + shadow (y=9)
    cv.hline(4, 43, 8, wh[6])
    cv.hline(6, 41, 9, sl[1])

    # Front Left & Right Heavy Stainless Tubular Upright Posts (x=3..5 and x=42..44, y=8..45)
    for px, lit_c, mid_c in ((3, wh[6], sl[5]), (42, sl[5], sl[3])):
        cv.fill_rect(px, 8, px + 2, 45, sl[0])
        cv.vline(px + 1, 8, 44, lit_c)
        cv.vline(px + 2, 8, 44, mid_c)

    # --- RETRACTABLE SECURITY STRAPS & DIAL-LOCK BOXES across both tiers! ---
    # Dial-lock reel housings mounted on left upright post (y=17..19 and y=34..36)
    for ly in (17, 34):
        cv.fill_rect(4, ly, 7, ly + 2, ku[1])
        cv.set(5, ly + 1, yl[5])         # lock status dot
        # Taut high-visibility yellow-and-orange security retention belt stretched across suitcases!
        cv.hline(7, 41, ly + 1, yl[4])
        for bx in range(9, 40, 4):
            cv.set(bx, ly + 1, og[4])    # woven safety chevron ticks
        # Chrome belt buckle clasp in middle & right latch anchor
        cv.fill_rect(22, ly, 24, ly + 2, sl[5])
        cv.set(23, ly + 1, ku[1])
        cv.fill_rect(40, ly, 42, ly + 2, sl[4])

    cv.save("jp-j15-train-luggage-rk")


# ---------------------------------------------------------------------------
# 9. jp-j15-station-souvenir (4x2 = 64x32, Class B)
#    Bright Japanese train-station souvenir gift counter neatly stacked with
#    wrapped regional sweet boxes, matcha cookies and gift tins.
# ---------------------------------------------------------------------------
def gen_station_souvenir() -> None:
    cv = Canvas(64, 32)
    wd = P["wood"]
    cd = P["cedar"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    cw = P["coolwhite"]
    pk = P["pink"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    gn = P["green"]
    fl = P["foliage"]
    nv = P["navy"]
    bl = P["blue"]
    sl = P["steel"]
    ku = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.fill_rect(5, 29, 61, 30, ap[1])
    cv.hline(7, 60, 31, ap[1])

    # Bright Hinoki & Cream Omiyage Island Counter Base (x=2..61, y=10..29)
    cv.fill_rect(2, 10, 61, 29, dw[1])

    # 8px Deep 3/4 Bright Cream-Wood Display Counter Deck (y=11..18 + y=19 crisp front bevel!)
    cv.fill_rect(3, 11, 60, 18, cr[5])
    cv.hline(3, 60, 11, cd[5])           # warm wooden back trim rail
    cv.hline(3, 60, 18, cr[6])
    cv.hline(3, 60, 19, wh[6])           # crisp 1px front counter lip highlight
    cv.hline(3, 60, 20, cd[4])           # warm cedar trim molding under counter lip

    # Stepped Back Display Riser Shelf along rear of counter (x=5..58, y=7..13)
    cv.fill_rect(5, 7, 58, 13, wd[2])
    cv.fill_rect(6, 8, 57, 11, cr[6])
    cv.hline(6, 57, 12, cd[5])

    # --- ZONE 1 (Left, x=5..22): Wrapped Regional Sweet Boxes (銘菓 / Sakura & Custard Boxes) ---
    # Back stacked pastel-yellow custard sweet boxes ("東京ばな奈 / 銘菓" vibe: x=6..14, y=3..11)
    cv.fill_rect(6, 3, 14, 11, wd[2])
    cv.fill_rect(7, 4, 13, 7, yl[5])     # 4px 3/4 pastel yellow box top
    cv.hline(7, 13, 8, yl[6 - 1])
    cv.fill_rect(7, 9, 13, 10, yl[4])    # front side of box
    cv.fill_rect(9, 4, 11, 10, rd[4])    # festive red noshi ribbon wrap
    cv.set(10, 5, wh[6])                 # tiny white mizuhiki knot

    # Sakura-pink wrapped regional wagashi box stack (x=15..22, y=4..12)
    cv.fill_rect(15, 4, 22, 12, pk[1])
    cv.fill_rect(16, 5, 21, 8, pk[5])    # 4px 3/4 pink noshi top
    cv.fill_rect(16, 9, 21, 11, pk[4])
    cv.hline(17, 20, 6, wh[6])           # white calligraphy label

    # Front row sweet box + open golden wagashi tasting sample tray! (x=6..22, y=12..18)
    cv.fill_rect(6, 12, 14, 17, cr[2])
    cv.fill_rect(7, 13, 13, 15, wh[6])   # crisp white wrapped sweet box top
    cv.hline(7, 13, 16, pk[4])
    cv.vline(10, 13, 16, rd[4])          # red ribbon
    # Open wooden sample tray showing 3 cute golden manju sweets (x=15..22, y=13..17)
    cv.fill_rect(15, 13, 22, 17, wd[2])
    cv.fill_rect(16, 14, 21, 16, cr[6])
    for mx in (16, 18, 20):
        cv.set(mx, 15, og[4])
        cv.set(mx, 14, yl[5])

    # --- ZONE 2 (Center, x=24..41): Uji Matcha Cookies & Green Gift Boxes ---
    # Tall stacked signature Matcha Cookie Boxes (x=24..33, y=2..11)
    cv.fill_rect(24, 2, 33, 11, fl[0])
    cv.fill_rect(25, 3, 32, 6, fl[4])    # 4px 3/4 matcha-green box top
    cv.hline(25, 32, 7, fl[5])           # front edge highlight
    cv.fill_rect(25, 8, 32, 10, fl[3])   # box front face
    # White & gold foil Uji Matcha seal band
    cv.fill_rect(27, 3, 30, 10, wh[6])
    cv.hline(28, 29, 5, fl[3])
    cv.set(28, 8, yl[5])

    # Second Matcha roll/baumkuchen box beside it (x=34..41, y=4..11)
    cv.fill_rect(34, 4, 41, 11, gn[0])
    cv.fill_rect(35, 5, 40, 8, gn[4])
    cv.fill_rect(35, 9, 40, 10, gn[3])
    cv.hline(36, 39, 6, yl[5])           # gold crest

    # Front row: Open Matcha Cookie Display Box showing crisp green sandwich cookies! (x=25..41, y=12..17)
    cv.fill_rect(25, 12, 34, 17, fl[1])
    cv.fill_rect(26, 13, 33, 16, cr[5])
    # 6 neat square green matcha langue-de-chat cookies inside display box
    for cx in (27, 29, 31):
        cv.set(cx, 13, fl[4])
        cv.set(cx, 14, wh[6])            # white chocolate sandwich filling glint
        cv.set(cx, 15, fl[3])
    # Small yellow "人気No.1" POP price card stand (x=36..41, y=12..17)
    cv.fill_rect(36, 12, 41, 17, rd[3])
    cv.fill_rect(37, 13, 40, 16, yl[5])
    cv.hline(38, 39, 14, rd[4])

    # --- ZONE 3 (Right, x=43..59): Decorative Metallic & Lacquer Gift Tins ---
    # Royal Indigo & Gold Embossed Square Biscuit Tin (x=43..51, y=3..11)
    cv.fill_rect(43, 3, 51, 11, nv[0])
    cv.fill_rect(44, 4, 50, 7, nv[4])    # 4px 3/4 tin lid
    cv.hline(44, 50, 7, sl[6])           # metallic silver lid rim
    cv.fill_rect(44, 8, 50, 10, nv[3])
    cv.fill_rect(46, 5, 48, 6, yl[5])    # embossed gold crest on lid

    # Round Vermilion-Red & Brushed-Silver Gift Tins (x=52..59, y=4..17)
    # Back round brushed-silver tea/cookie canister tin (x=52..58, y=4..11)
    cv.fill_rect(52, 5, 58, 11, sl[1])
    cv.fill_ellipse(55.0, 5.5, 2.8, 1.6, wh[6])  # round 3/4 silver tin lid
    cv.fill_rect(53, 7, 57, 10, sl[5])
    cv.vline(53, 7, 10, wh[6])
    cv.hline(54, 56, 8, bl[3])

    # Front round vermilion-and-gold lacquer cookie tin (x=44..51, y=12..17) & silver assortment tin (x=52..59, y=12..17)
    cv.fill_rect(44, 12, 51, 17, rd[1])
    cv.fill_ellipse(47.5, 13.5, 3.2, 1.5, rd[5])
    cv.fill_rect(45, 15, 50, 16, rd[3])
    cv.hline(46, 49, 14, yl[5])          # gold band around red tin

    cv.fill_rect(52, 12, 59, 17, sl[1])
    cv.fill_rect(53, 13, 58, 15, cw[5])  # rectangular silver wafer tin 3/4 top
    cv.hline(53, 58, 16, sl[4])
    cv.fill_rect(55, 13, 56, 15, yl[4])  # gold ribbon

    # --- FRONT COUNTER APRON: Paper Gift Bag Cubby & Red "おみやげ" Sign (y=21..28) ---
    cv.fill_rect(3, 21, 60, 28, cd[4])
    cv.vline(3, 21, 28, cd[5])
    cv.vline(60, 21, 28, wd[2])

    # Recessed illuminated lower storage cubby (x=6..42, y=21..27) stocked with crisp paper souvenir bags
    cv.fill_rect(6, 21, 42, 27, dw[1])
    cv.hline(7, 41, 27, cd[5])
    for gx, bag_c, stripe_c in ((8, wh[6], rd[4]), (14, wh[6], fl[4]), (20, cr[6], nv[3]), (26, pk[5], wh[6]), (32, yl[5], og[4]), (37, wh[6], gn[4])):
        cv.fill_rect(gx, 22, gx + 4, 26, bag_c)
        cv.hline(gx, gx + 4, 25, stripe_c)
        cv.set(gx + 2, 22, dw[1])        # bag carry handle notch

    # Cheerful Red-and-White "おみやげ (SOUVENIR)" Sign Plaque on Right Front (x=45..58, y=21..27)
    cv.fill_rect(45, 21, 58, 27, rd[3])
    cv.stroke_rect(46, 22, 57, 26, wh[6])
    cv.hline(48, 55, 24, wh[6])          # crisp white banner lettering
    cv.set(50, 23, yl[5])
    cv.set(53, 25, yl[5])

    # Recessed dark kickplate (y=28)
    cv.hline(4, 59, 28, dw[0])

    cv.save("jp-j15-station-souvenir")


# ---------------------------------------------------------------------------
# 10. jp-j15-train-toilet-dr (3x3 = 48x48, Class A)
#     Curved white Japanese express-train vestibule multi-purpose restroom door
#     with glowing green vacant indicator and blue accessibility sign.
# ---------------------------------------------------------------------------
def gen_train_toilet_dr() -> None:
    cv = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sl = P["steel"]
    ku = P["kuro"]
    gn = P["green"]
    fl = P["foliage"]
    bl = P["blue"]
    tl = P["teal"]
    yl = P["yellow"]
    ap = P["asphalt"]

    # Helper: convex curve Y-offset across pod width x=5..42 (peaks +2px in center x=17..30)
    def curve_dy(x: int) -> int:
        dist = abs(x - 23.5)
        if dist <= 7.0:
            return 2
        if dist <= 13.0:
            return 1
        return 0

    # Curved ground contact shadow following convex cylindrical base
    for x in range(6, 45):
        cy_bot = 43 + curve_dy(min(max(x - 1, 5), 42))
        cv.vline(x, cy_bot + 1, min(47, cy_bot + 2), ap[1])

    # --- Class A Convex 3/4 Cylindrical Pod Top Cap (x=5..42, y=2..9 -> 6..8px deep 3/4 top!) ---
    # Back straight bulkhead wall line at y=2, curving smoothly forward to y=7..9 in front!
    for x in range(5, 43):
        f_y = 7 + curve_dy(x)
        # Outer dark outline at back & sides
        cv.set(x, 2, cw[0])
        # Cylindrical horizontal shading on 3/4 top cap
        if x < 14:
            top_c = wh[5]
        elif x < 31:
            top_c = cw[5]
        elif x < 38:
            top_c = cw[4]
        else:
            top_c = cw[3]
        cv.vline(x, 3, f_y - 1, top_c)
        # Recessed ventilation grille ring along rear of pod ceiling (y=4)
        if 11 <= x <= 36 and x % 2 == 0:
            cv.set(x, 4, cw[2])
        # Crisp 1px bright curved front lip highlight + 1px overhang shadow!
        cv.set(x, f_y, wh[6] if x < 36 else cw[5])
        cv.set(x, f_y + 1, cw[1])

    # --- Cylindrical Curved White Pod Body & Flush Curved Sliding Door (x=5..42, y=9..45) ---
    for x in range(5, 43):
        dy = curve_dy(x)
        top_body = 9 + dy
        bot_body = 42 + dy

        # Smooth horizontal cylindrical shading from sunlit left -> bright center -> shaded right
        if x in (5, 42):
            body_c = sl[1]
        elif x <= 10:
            body_c = wh[6]
        elif x <= 25:
            body_c = wh[5]
        elif x <= 33:
            body_c = cw[5]
        elif x <= 38:
            body_c = cw[4]
        else:
            body_c = cw[2]

        cv.vline(x, top_body, bot_body, body_c)

        # Curved stainless bottom kick-gasket & threshold rail (bot_body..bot_body+1)
        if 5 < x < 42:
            cv.set(x, bot_body, sl[4] if x < 32 else sl[2])
            cv.set(x, bot_body + 1, ku[1])

    # Curved Automatic Sliding Door Track Seams (Door span: x=12..33)
    for x in range(12, 34):
        dy = curve_dy(x)
        cv.set(x, 11 + dy, cw[1])        # upper curved sliding door track seam
        cv.set(x, 41 + dy, sl[3])        # lower curved door guide track
        cv.set(x, 42 + dy, ku[1])
    # Left closing rubber gasket seam (x=12) & Right curved pocket seam (x=33)
    cv.vline(12, 12 + curve_dy(12), 42 + curve_dy(12), ku[2])
    cv.vline(33, 12 + curve_dy(33), 42 + curve_dy(33), cw[1])

    # --- GLOWING GREEN VACANT INDICATOR ("空 / VACANT") ---
    # 1) Upper Crown Curved Status Indicator Window above door (x=17..30, y=9..12)
    cv.fill_rect(17, 10, 30, 12, ku[1])
    # Soft emerald glow halo on surrounding white frame
    cv.hline(17, 30, 9, gn[5])
    # Vivid glowing emerald-green LED indicator strip
    cv.fill_rect(18, 10, 29, 11, gn[4])
    cv.hline(19, 24, 11, fl[6])          # super bright green-white LED core ("空 VACANT")
    cv.set(27, 11, wh[6])

    # 2) Eye-level Side Vacant LED + Touch Open/Close Switch Panel (x=35..39, y=20..34)
    cv.fill_rect(35, 20, 39, 34, sl[2])
    cv.fill_rect(36, 21, 38, 33, sl[5])
    # Glowing green vacant lamp on switch panel (y=21..23)
    cv.fill_rect(36, 21, 38, 23, ku[1])
    cv.hline(36, 38, 22, gn[4])
    cv.set(37, 22, fl[6])
    # Yellow tactile braille label plate (y=25..26)
    cv.hline(36, 38, 25, yl[4])
    # Illuminated green circular "開 OPEN" touch button (y=28..30)
    cv.fill_rect(36, 28, 38, 30, gn[3])
    cv.set(37, 29, wh[6])
    # Silver "閉" sensor below (y=32)
    cv.set(37, 32, sl[2])

    # Recessed Vertical Stainless Assist Grab Handle on Sliding Door (x=14..15, y=25..33)
    cv.fill_rect(14, 25, 15, 33, sl[3])
    cv.vline(15, 25, 33, wh[6])

    # --- BLUE ACCESSIBILITY SIGN & UNIVERSAL PICTOGRAMS ON CURVED DOOR ---
    # Main JR-Blue Wheelchair Accessibility Plaque (x=18..28, y=18..28)
    cv.fill_rect(18, 18, 28, 28, bl[1])
    cv.fill_rect(19, 19, 27, 27, bl[3])
    cv.hline(19, 27, 19, bl[4])          # subtle highlight along top of blue plaque

    # Crisp Readable Pixel Wheelchair Symbol in Pure White (wh[6]) inside x=20..26, y=20..26!
    cv.set(23, 20, wh[6])                # head dot
    cv.vline(23, 21, 23, wh[6])          # spine
    cv.hline(23, 25, 22, wh[6])          # armrest forward
    cv.hline(23, 25, 23, wh[6])          # seat
    cv.vline(25, 23, 25, wh[6])          # leg down
    cv.set(26, 25, wh[6])                # footrest
    # Wheelchair wheel arc (left-bottom circle around 22,24)
    cv.hline(21, 23, 26, wh[6])
    cv.vline(20, 24, 25, wh[6])
    cv.set(21, 23, wh[6])
    cv.set(24, 25, wh[6])

    # Secondary Universal Pictogram Badges below (x=19..27, y=30..33: Baby-Care & Ostomate Teal Badges)
    cv.fill_rect(19, 30, 22, 33, tl[2])
    cv.fill_rect(20, 31, 21, 32, wh[6])
    cv.fill_rect(24, 30, 27, 33, sl[3])
    cv.set(25, 31, wh[6])
    cv.set(26, 32, wh[6])

    # Subtle vertical specular highlight band on left-center of curved white pod (x=9..10)
    cv.vline(9, 11, 41, wh[6])

    cv.save("jp-j15-train-toilet-dr")


# ---------------------------------------------------------------------------
# QA Preview Sheet Builder (4x scale + 1x corner thumbnail + grid & labels)
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 340
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J15 Train Station Interior - Batch j15_b05 Shinkansen, Green Car, Ekiben & Sleeper Train (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j15-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_shinkansen_seat()
    gen_green_car_seat()
    gen_shinkansen_cart()
    gen_ekiben_shop_cnt()
    gen_sleeper_bunk_2()
    gen_train_washbasin()
    gen_shinkansen_door()
    gen_train_luggage_rk()
    gen_station_souvenir()
    gen_train_toilet_dr()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
