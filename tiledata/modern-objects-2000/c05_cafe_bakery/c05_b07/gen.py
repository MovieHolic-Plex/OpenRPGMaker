#!/usr/bin/env python3
"""
Blank-slate 1-Pass Pixel Art Generator for Modern Objects 2,000
Category: c05_cafe_bakery | Batch: c05_b07 (원두·티·굿즈·머천다이즈 진열 10종)
Palette: strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0)
Perspective: Form-Class A/B/C 3/4 Orthographic Top-Down
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed.add((r, g, b))
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[x, y] = c

    def validate(self, name: str) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                if a == 0:
                    continue
                assert a == 255, f"{name}: alpha violation at ({x},{y}) a={a}"
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, f"{name}: palette violation at ({x},{y}) rgb={(r,g,b)}"


def draw_coffee_bag(
    cv: Canvas,
    x0: int,
    y_bot: int,
    h: int,
    ramp: list[tuple[int, int, int, int]],
    label_c: tuple[int, int, int, int],
    accent_c: tuple[int, int, int, int],
    tie_c: tuple[int, int, int, int],
) -> None:
    """Draw a 5px-wide stand-up gusseted specialty coffee pouch with 3/4 shoulder & tin-tie."""
    y_top = y_bot - h + 1
    # Top sealed fin + tin-tie clip
    cv.hline(x0 + 1, x0 + 3, y_top, ramp[min(len(ramp) - 1, 5)])
    cv.set(x0 + 2, y_top, tie_c)
    # 3/4 pouch shoulder (angled gusset)
    cv.set(x0, y_top + 1, ramp[min(len(ramp) - 1, 4)])
    cv.hline(x0 + 1, x0 + 3, y_top + 1, ramp[min(len(ramp) - 1, 5)])
    cv.set(x0 + 4, y_top + 1, ramp[max(0, min(len(ramp) - 1, 3))])
    # Main matte pouch body
    for y in range(y_top + 2, y_bot + 1):
        cv.set(x0, y, ramp[min(len(ramp) - 1, 4)])
        cv.set(x0 + 1, y, ramp[min(len(ramp) - 1, 5)])
        cv.set(x0 + 2, y, ramp[min(len(ramp) - 1, 4)])
        cv.set(x0 + 3, y, ramp[max(0, min(len(ramp) - 1, 3))])
        cv.set(x0 + 4, y, ramp[max(0, min(len(ramp) - 1, 2))])
    # Minimalist roastery belly label (3x3)
    ly = y_bot - 3
    cv.rect(x0 + 1, ly, x0 + 3, ly + 2, label_c)
    cv.hline(x0 + 1, x0 + 3, ly + 1, accent_c)


# ==============================================================================
# 1. mo2k-c05-bean-shelf-retail (2x3 -> 32x48, Class A)
# Warm oak café retail display shelf lined with colorful matte kraft coffee-bean bags and tasting cards
# ==============================================================================
def gen_bean_shelf_retail() -> Image.Image:
    cv = Canvas(32, 48)
    cedar, wood, dw = P["cedar"], P["wood"], P["darkwood"]
    sh = P["asphalt"][1]

    # Ground contact shadow
    cv.hline(3, 30, 47, sh)
    cv.vline(30, 43, 47, sh)

    # Outer oak cabinet frame (x=2..29, y=2..46) - strict vertical straight sides
    cv.hline(3, 28, 2, wood[1])
    cv.set(2, 3, wood[1])
    cv.set(29, 3, wood[0])

    # Class A 6px deep 3/4 oak top surface (y=3..8)
    cv.rect(3, 3, 28, 8, cedar[4])
    cv.rect(3, 3, 19, 5, cedar[5])  # top-left warm light
    cv.hline(5, 15, 4, cedar[3])    # subtle wood grain
    cv.hline(17, 26, 6, cedar[3])
    cv.vline(28, 3, 8, cedar[3])
    # Top small folded coffee sign card / brass trim bar on front-center of top
    cv.hline(3, 24, 9, cedar[6])    # bright 1px front lip
    cv.hline(25, 28, 9, cedar[5])
    cv.hline(3, 28, 10, wood[4])    # front cornice fascia
    # Tiny roastery brass badge on cornice
    cv.hline(13, 18, 10, P["yellow"][4])
    cv.set(13, 10, P["yellow"][5])
    cv.set(18, 10, P["yellow"][2])

    # Vertical side cheek pillars (x=2..4 and x=27..29)
    cv.vline(2, 3, 45, wood[1])
    cv.vline(3, 9, 45, cedar[5])
    cv.vline(4, 11, 41, wood[3])

    cv.vline(27, 11, 41, wood[2])
    cv.vline(28, 9, 45, cedar[3])
    cv.vline(29, 3, 45, wood[0])

    # Recessed dark shiplap back wall (x=5..26, y=11..41)
    cv.rect(5, 11, 26, 41, dw[2])
    for sx in (10, 16, 21):
        cv.vline(sx, 11, 41, dw[1])
    cv.hline(5, 26, 11, dw[0])  # deep eave shadow

    # --- Tier 1 (y=12..19, shelf y=20..21) ---
    draw_coffee_bag(cv, 5, 19, 7, P["cha"], P["cream"][6], P["brick"][4], P["yellow"][4])
    draw_coffee_bag(cv, 11, 19, 7, P["kuro"], P["cream"][6], P["yellow"][4], P["yellow"][5])
    draw_coffee_bag(cv, 16, 19, 7, P["midori"], P["white"][6], P["green"][3], P["cream"][5])
    draw_coffee_bag(cv, 22, 19, 7, P["aka"], P["cream"][6], P["red"][3], P["yellow"][4])

    cv.hline(4, 27, 20, cedar[5])
    cv.hline(4, 27, 21, wood[3])
    cv.hline(5, 26, 22, dw[0])
    # Tasting note cards clipped to Tier 1 front edge
    for cx, dot in ((6, P["brick"][4]), (12, P["yellow"][4]), (17, P["green"][3]), (23, P["red"][4])):
        cv.rect(cx, 20, cx + 2, 21, P["white"][6])
        cv.set(cx + 2, 21, P["cream"][4])
        cv.set(cx, 20, dot)

    # --- Tier 2 (y=23..30, shelf y=31..32) ---
    draw_coffee_bag(cv, 5, 30, 7, P["cream"], P["navy"][3], P["blue"][4], P["kuro"][2])
    draw_coffee_bag(cv, 11, 30, 7, P["navy"], P["cream"][6], P["orange"][4], P["yellow"][4])
    draw_coffee_bag(cv, 16, 30, 7, P["straw"], P["white"][6], P["teal"][3], P["wood"][2])
    draw_coffee_bag(cv, 22, 30, 7, P["pink"], P["white"][6], P["pink"][2], P["yellow"][4])

    cv.hline(4, 27, 31, cedar[5])
    cv.hline(4, 27, 32, wood[3])
    cv.hline(5, 26, 33, dw[0])
    for cx, dot in ((6, P["blue"][4]), (12, P["orange"][4]), (18, P["teal"][4])):
        cv.rect(cx, 31, cx + 2, 32, P["white"][6])
        cv.set(cx + 2, 32, P["cream"][4])
        cv.set(cx, 31, dot)

    # --- Tier 3: Drip-bag Gift Boxes & 1kg Roaster Bulk Bag (y=34..40, shelf y=41) ---
    # Box 1 (x=5..11, y=35..40) - Cream & Gold drip-bag box with 2px 3/4 top
    cv.rect(5, 35, 11, 36, P["cream"][6])
    cv.rect(5, 37, 11, 40, P["cream"][4])
    cv.vline(11, 36, 40, P["cream"][2])
    cv.hline(6, 10, 38, P["yellow"][3])
    cv.hline(7, 9, 39, P["wood"][2])
    # Box 2 (x=13..19, y=35..40) - Teal Specialty Drip Box
    cv.rect(13, 35, 19, 36, P["teal"][5])
    cv.rect(13, 37, 19, 40, P["teal"][3])
    cv.vline(19, 36, 40, P["teal"][1])
    cv.rect(15, 38, 17, 39, P["cream"][6])
    # Bulk 1kg Kraft Bag (x=21..26, y=34..40)
    cv.hline(22, 25, 34, P["cha"][6])
    cv.rect(21, 35, 26, 40, P["cha"][5])
    cv.vline(25, 35, 40, P["cha"][3])
    cv.vline(26, 35, 40, P["cha"][2])
    cv.rect(22, 37, 24, 39, P["kuro"][2])
    cv.set(23, 38, P["orange"][4])

    cv.hline(3, 28, 41, cedar[5])

    # --- Lower Storage Drawers & Plinth (y=42..46) ---
    cv.rect(3, 42, 28, 45, wood[2])
    # Left drawer
    cv.rect(4, 42, 15, 44, cedar[4])
    cv.hline(4, 15, 42, cedar[5])
    cv.hline(8, 11, 43, P["yellow"][4])
    # Right drawer
    cv.rect(17, 42, 27, 44, cedar[3])
    cv.hline(17, 27, 42, cedar[4])
    cv.hline(21, 24, 43, P["yellow"][3])
    # Base plinth
    cv.hline(2, 29, 46, wood[0])

    cv.validate("mo2k-c05-bean-shelf-retail")
    return cv.img


# ==============================================================================
# 2. mo2k-c05-tumbler-display (2x3 -> 32x48, Class A)
# Modern white-and-oak café merchandise shelf displaying pastel insulated tumblers, ceramic mugs, and canvas totes
# ==============================================================================
def gen_tumbler_display() -> Image.Image:
    cv = Canvas(32, 48)
    wh, cw, cedar, wood = P["white"], P["coolwhite"], P["cedar"], P["wood"]
    sh = P["asphalt"][1]

    # Contact shadow
    cv.hline(3, 30, 47, sh)
    cv.vline(30, 43, 47, sh)

    # Outer Nordic matte-white frame with oak accents (x=2..29, y=2..46)
    cv.hline(3, 28, 2, cw[1])
    cv.set(2, 3, cw[1])
    cv.set(29, 3, cw[0])

    # Class A 6px deep 3/4 matte-white top surface (y=3..8)
    cv.rect(3, 3, 28, 8, wh[5])
    cv.rect(20, 4, 28, 8, wh[4])
    # Subtle oak inlay line on top
    cv.rect(5, 4, 26, 7, wh[5])
    cv.hline(5, 26, 4, cedar[5])
    cv.hline(3, 25, 9, wh[6])     # crisp 1px front white bevel
    cv.hline(26, 28, 9, wh[5])
    cv.hline(3, 28, 10, cedar[5])  # natural oak trim fascia
    cv.hline(22, 28, 10, cedar[4])
    # Minimalist dark MD badge
    cv.hline(14, 17, 10, P["kuro"][1])

    # Side vertical white pillars
    cv.vline(2, 3, 45, cw[1])
    cv.vline(3, 9, 44, wh[6])
    cv.vline(4, 11, 43, wh[4])

    cv.vline(27, 11, 43, cw[3])
    cv.vline(28, 9, 44, wh[3])
    cv.vline(29, 3, 45, cw[0])

    # Warm gallery-lit cream niche back wall (x=5..26, y=11..43)
    cv.rect(5, 11, 26, 43, P["kinari"][3])
    cv.hline(5, 26, 11, cw[1])  # top under-lip shadow
    cv.hline(5, 26, 12, P["cream"][5])  # warm hidden LED strip wash!

    # --- Tier 1: Pastel Insulated Tumblers (y=13..20, oak shelf y=21..22) ---
    tumblers = [
        (5, 3, 7, P["pink"], P["steel"][5]),
        (9, 3, 7, P["teal"], wh[6]),
        (13, 4, 7, P["cream"], P["kuro"][2]),  # tall thermal bottle with handle cap
        (18, 3, 7, P["blue"], P["steel"][5]),
        (22, 4, 7, P["kuro"], P["steel"][6]),  # wide matte black mug-tumbler
    ]
    for tx, tw, th, ramp, lid_c in tumblers:
        ty = 20 - th + 1
        # 3/4 drink lid cap
        cv.hline(tx, tx + tw - 1, ty, lid_c)
        if tx == 13:
            cv.hline(tx + 1, tx + 2, ty - 1, P["kuro"][3])
        # Insulated cylinder body
        for y in range(ty + 1, 21):
            cv.set(tx, y, ramp[min(len(ramp) - 1, 5)])
            cv.set(tx + 1, y, ramp[min(len(ramp) - 1, 4)])
            if tw >= 3:
                cv.set(tx + 2, y, ramp[max(0, min(len(ramp) - 1, 3))])
            if tw == 4:
                cv.set(tx + 3, y, ramp[max(0, min(len(ramp) - 1, 2))])
        # Minimalist laser-etched brand dot near bottom
        cv.set(tx + 1, 19, wh[6] if ramp != P["cream"] else P["wood"][3])

    cv.hline(4, 27, 21, cedar[6])
    cv.hline(4, 27, 22, cedar[4])
    cv.hline(5, 26, 23, P["kinari"][1])
    cv.hline(5, 26, 24, P["cream"][5])  # LED wash

    # --- Tier 2: Ceramic Mugs & MD Gift Box (y=25..31, oak shelf y=32..33) ---
    # 1) Stacked Cream Ceramic Mugs (x=5..9, y=25..31)
    cv.hline(6, 8, 25, wood[2])       # dark inner coffee rim
    cv.rect(5, 26, 8, 28, wh[6])
    cv.vline(8, 26, 28, wh[4])
    cv.set(9, 27, wh[5])              # upper mug handle
    cv.hline(5, 8, 28, cw[3])         # stack seam
    cv.rect(5, 29, 8, 31, P["cream"][5])
    cv.vline(8, 29, 31, P["cream"][3])
    cv.set(9, 30, P["cream"][4])      # lower mug handle

    # 2) Sunny Mustard Ceramic Mug (x=11..15, y=27..31)
    cv.hline(11, 14, 27, wood[2])
    cv.rect(11, 28, 14, 31, P["yellow"][4])
    cv.vline(11, 28, 31, P["yellow"][5])
    cv.vline(14, 28, 31, P["yellow"][2])
    cv.set(15, 29, P["yellow"][4])    # ear handle
    cv.set(15, 30, P["yellow"][3])

    # 3) Sage Stoneware Mug (x=17..20, y=27..31)
    cv.hline(17, 19, 27, P["midori"][2])
    cv.rect(17, 28, 19, 31, P["midori"][5])
    cv.vline(17, 28, 31, P["midori"][6])
    cv.vline(19, 28, 31, P["midori"][3])
    cv.set(20, 29, P["midori"][4])

    # 4) Windowed MD Gift Box (x=22..26, y=26..31)
    cv.rect(22, 26, 26, 27, wh[6])    # 3/4 top
    cv.rect(22, 28, 26, 31, wh[4])
    cv.rect(23, 28, 25, 30, P["brick"][4])  # terracotta mug inside window!
    cv.set(23, 28, P["brick"][6])

    cv.hline(4, 27, 32, cedar[6])
    cv.hline(4, 27, 33, cedar[4])
    cv.hline(5, 26, 34, P["kinari"][1])

    # --- Tier 3: Canvas Café Tote Bags (y=35..43) ---
    # Left standing/leaning Ecru Canvas Tote with straps & coffee emblem (x=5..13, y=35..43)
    cv.vline(7, 35, 37, P["cha"][4])   # left woven strap
    cv.vline(11, 35, 37, P["cha"][3])  # right woven strap
    cv.rect(6, 37, 12, 43, P["cream"][5])
    cv.vline(6, 37, 43, P["cream"][6])
    cv.vline(12, 37, 43, P["cream"][3])
    # Minimalist printed coffee cup motif on tote
    cv.rect(8, 39, 10, 41, wood[3])
    cv.hline(8, 10, 39, P["brick"][4])

    # Center neat stack of folded totes (x=14..19, y=38..43)
    cv.rect(14, 38, 19, 39, P["cream"][6])   # 3/4 top folded fabric face
    cv.hline(14, 19, 40, P["cream"][4])
    cv.hline(14, 19, 41, P["midori"][5])
    cv.hline(14, 19, 42, P["navy"][4])
    cv.hline(14, 19, 43, P["navy"][2])

    # Right Sage Eco Tote Bag (x=21..26, y=35..43)
    cv.vline(22, 35, 37, wh[5])
    cv.vline(25, 35, 37, wh[4])
    cv.rect(21, 37, 26, 43, P["moss"][4])
    cv.vline(21, 37, 43, P["moss"][5])
    cv.vline(26, 37, 43, P["moss"][2])
    cv.rect(23, 39, 24, 41, P["cream"][6])  # woven label patch

    # Natural oak bottom plinth (y=44..46)
    cv.hline(3, 28, 44, cedar[5])
    cv.hline(3, 28, 45, cedar[4])
    cv.hline(2, 29, 46, wood[1])

    cv.validate("mo2k-c05-tumbler-display")
    return cv.img


# ==============================================================================
# 3. mo2k-c05-tea-tin-wall (2x3 -> 32x48, Class A)
# Boutique dark-wood tea-salon wall cabinet lined with color-coded cylindrical brass-lid loose-leaf tea tins
# ==============================================================================
def draw_tea_tin(cv: Canvas, x0: int, y_bot: int, ramp: list[tuple[int, int, int, int]]) -> None:
    """5px wide x 7px tall cylindrical loose-leaf tea canister with brass lid & crest."""
    yel = P["yellow"]
    y_top = y_bot - 6
    # Gleaming 3/4 elliptical brass dome lid (2px)
    cv.hline(x0 + 1, x0 + 3, y_top, yel[4])
    cv.set(x0 + 1, y_top, yel[5])
    cv.hline(x0, x0 + 4, y_top + 1, yel[3])
    cv.set(x0 + 1, y_top + 1, yel[5])
    cv.set(x0 + 4, y_top + 1, yel[1])
    # Jewel-toned cylindrical body (5px tall)
    for y in range(y_top + 2, y_bot + 1):
        cv.set(x0, y, ramp[min(len(ramp) - 1, 3)])
        cv.set(x0 + 1, y, ramp[min(len(ramp) - 1, 4)])
        cv.set(x0 + 2, y, ramp[min(len(ramp) - 1, 3)])
        cv.set(x0 + 3, y, ramp[max(0, min(len(ramp) - 1, 2))])
        cv.set(x0 + 4, y, ramp[max(0, min(len(ramp) - 1, 1))])
    # Boutique cream & gold tea crest label
    ly = y_top + 3
    cv.set(x0 + 2, ly, yel[4])
    cv.hline(x0 + 1, x0 + 3, ly + 1, P["cream"][6])
    cv.set(x0 + 2, ly + 1, ramp[max(0, min(len(ramp) - 1, 2))])
    cv.set(x0 + 2, ly + 2, P["cream"][5])


def gen_tea_tin_wall() -> Image.Image:
    cv = Canvas(32, 48)
    dw, wood, yel = P["darkwood"], P["wood"], P["yellow"]
    sh = P["asphalt"][1]

    # Contact shadow
    cv.hline(3, 30, 47, sh)
    cv.vline(30, 43, 47, sh)

    # Outer dark walnut apothecary cabinet (x=2..29, y=2..46)
    cv.hline(3, 28, 2, dw[0])
    cv.set(2, 3, dw[0])
    cv.set(29, 3, dw[0])

    # Class A 6px deep polished dark-walnut top plane (y=3..8)
    cv.rect(3, 3, 28, 8, dw[4])
    cv.rect(4, 3, 18, 6, dw[5])      # warm polished sheen
    cv.hline(6, 14, 4, wood[4])
    cv.vline(28, 3, 8, dw[3])
    # Cornice molding with brass inlay (y=9..10)
    cv.hline(3, 28, 9, wood[4])
    cv.hline(3, 18, 9, wood[5])
    cv.hline(14, 17, 9, yel[4])      # boutique brass crest
    cv.set(4, 9, yel[4])
    cv.set(27, 9, yel[3])
    cv.hline(3, 28, 10, dw[2])

    # Left, Right & Center vertical apothecary pilasters (2-bay symmetry!)
    cv.vline(2, 3, 45, dw[0])
    cv.vline(3, 9, 45, dw[4])
    cv.vline(15, 11, 41, dw[3])
    cv.vline(16, 11, 41, dw[1])
    cv.vline(28, 9, 45, dw[3])
    cv.vline(29, 3, 45, dw[0])

    # Deep recessed tea niche backboards (x=4..14 and x=17..27)
    cv.rect(4, 11, 14, 40, dw[1])
    cv.rect(17, 11, 27, 40, dw[1])
    cv.hline(4, 14, 11, dw[0])
    cv.hline(17, 27, 11, dw[0])

    # --- Tier 1 Tea Tins (y=13..19, shelf y=20..21) ---
    draw_tea_tin(cv, 4, 19, P["navy"])    # Earl Grey Imperial
    draw_tea_tin(cv, 10, 19, P["red"])    # Crimson Hibiscus / Breakfast
    draw_tea_tin(cv, 17, 19, P["teal"])   # Jade Sencha
    draw_tea_tin(cv, 23, 19, P["orange"]) # Spiced Assam

    cv.hline(3, 28, 20, wood[4])
    cv.hline(3, 28, 21, dw[2])
    cv.set(15, 20, yel[3])

    # --- Tier 2 Tea Tins (y=23..29, shelf y=30..31) ---
    cv.hline(4, 14, 22, dw[0])
    cv.hline(17, 27, 22, dw[0])
    draw_tea_tin(cv, 4, 29, P["midori"])  # Eau-de-Nil Mint
    draw_tea_tin(cv, 10, 29, P["pink"])   # Rose Pekoe
    draw_tea_tin(cv, 17, 29, P["blue"])   # Blue Lady Oolong
    draw_tea_tin(cv, 23, 29, P["maple"])  # Rooibos Chai

    cv.hline(3, 28, 30, wood[4])
    cv.hline(3, 28, 31, dw[2])
    cv.set(15, 30, yel[3])

    # --- Tier 3 Tea Tins (y=33..39, shelf y=40..41) ---
    cv.hline(4, 14, 32, dw[0])
    cv.hline(17, 27, 32, dw[0])
    draw_tea_tin(cv, 4, 39, P["green"])   # Matcha Reserve
    draw_tea_tin(cv, 10, 39, P["yellow"]) # Golden Chamomile
    draw_tea_tin(cv, 17, 39, P["kuro"])   # Smoked Lapsang
    draw_tea_tin(cv, 23, 39, P["kinari"]) # Silver Needle White

    cv.hline(3, 28, 40, wood[4])
    cv.hline(3, 28, 41, dw[2])

    # --- Lower Apothecary Drawers (4 brass-pull drawers, y=42..46) ---
    cv.rect(3, 42, 28, 45, dw[1])
    for dx0, dx1 in ((4, 8), (10, 14), (17, 21), (23, 27)):
        cv.rect(dx0, 42, dx1, 44, dw[3])
        cv.hline(dx0, dx1, 42, wood[3])
        cv.hline(dx0 + 1, dx1 - 1, 43, yel[4])  # brass card frame pull
    cv.hline(2, 29, 46, dw[0])

    cv.validate("mo2k-c05-tea-tin-wall")
    return cv.img


# ==============================================================================
# 4. mo2k-c05-burlap-bean-sacks (2x2 -> 32x32, Class A)
# Plump stamped burlap green-coffee-bean sacks leaning against each other beside a wooden scoop
# ==============================================================================
def gen_burlap_bean_sacks() -> Image.Image:
    cv = Canvas(32, 32)
    straw, cha, soil, wood, cedar = P["straw"], P["cha"], P["soil"], P["wood"], P["cedar"]
    mid, moss = P["midori"], P["moss"]
    sh = P["asphalt"][1]

    # Ground shadow under roastery pallet
    cv.hline(3, 30, 31, sh)

    # Low wooden roastery pallet / dunnage platform (x=2..29, y=26..30)
    cv.rect(2, 26, 29, 27, cedar[4])
    cv.hline(2, 29, 26, cedar[5])
    cv.hline(2, 29, 28, wood[3])
    cv.rect(2, 29, 29, 30, wood[0])
    for bx in (3, 14, 25):
        cv.rect(bx, 28, bx + 3, 29, wood[4])
    cv.rect(7, 28, 13, 29, P["darkwood"][1])
    cv.rect(18, 28, 24, 29, P["darkwood"][1])

    # --- 1) Back-Left Tall Tied Jute Burlap Sack (x=3..16, y=2..26) ---
    cv.hline(7, 8, 2, straw[4])
    cv.hline(11, 12, 2, straw[3])
    cv.hline(6, 13, 3, straw[4])
    cv.set(9, 3, straw[2])
    cv.hline(7, 12, 4, straw[3])
    cv.hline(7, 12, 5, P["red"][3])  # red hemp twine tie
    cv.set(7, 5, P["red"][4])

    left_spans = {
        6: (5, 14), 7: (4, 15), 8: (3, 16), 9: (3, 16), 10: (3, 16),
        11: (3, 16), 12: (3, 16), 13: (3, 16), 14: (3, 16), 15: (3, 16),
        16: (3, 16), 17: (3, 16), 18: (3, 16), 19: (3, 16), 20: (3, 16),
        21: (3, 16), 22: (3, 16), 23: (3, 16), 24: (4, 15), 25: (4, 15),
    }
    for y, (x0, x1) in left_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 25:
                c = soil[1]
            elif x == x1:
                c = soil[0]
            elif x <= x0 + 3 and y <= 17:
                c = straw[5] if (x + y) % 3 != 0 else straw[4]
            elif x >= x1 - 2 or y >= 22:
                c = straw[2]
            else:
                c = straw[4] if (x * 2 + y) % 3 != 0 else straw[3]
            cv.set(x, y, c)
    # Stamped origin tricolor band & bean mark on tall sack
    cv.hline(5, 12, 10, P["green"][2])
    cv.hline(5, 12, 12, P["red"][2])
    cv.set(8, 11, soil[1])
    cv.set(9, 11, soil[1])

    # --- 2) Back-Right Plump Cinched-Pillow Burlap Sack Leaning Inward (x=15..29, y=4..25) ---
    # Tied top ears leaning slightly right
    cv.hline(20, 21, 4, cha[6])
    cv.hline(23, 25, 4, cha[5])
    cv.hline(19, 25, 5, cha[5])
    cv.hline(19, 24, 6, P["green"][2])  # green export twine tie!
    right_spans = {
        7: (17, 26), 8: (16, 27), 9: (15, 28), 10: (15, 29), 11: (15, 29),
        12: (15, 29), 13: (15, 29), 14: (15, 29), 15: (15, 29), 16: (15, 29),
        17: (15, 29), 18: (15, 29), 19: (15, 29), 20: (15, 29), 21: (15, 29),
        22: (15, 29), 23: (16, 28), 24: (16, 28), 25: (17, 27),
    }
    for y, (x0, x1) in right_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c = soil[1]
            elif x == x1 or y == 25:
                c = soil[0]
            elif x <= x0 + 4 and y <= 16:
                c = cha[6] if (x + y * 2) % 3 != 0 else cha[5]
            elif x >= x1 - 3 or y >= 21:
                c = cha[3]
            else:
                c = cha[5] if (x + y) % 3 != 0 else cha[4]
            cv.set(x, y, c)
    # Roastery stencil stamp on right sack
    cv.hline(19, 25, 11, soil[1])
    cv.rect(21, 13, 24, 15, P["red"][2])
    cv.set(22, 14, cha[5])
    cv.set(23, 14, cha[5])

    # --- 3) Front Rolled-Open Sack Overflowing with Green Coffee Beans (x=6..22, y=13..27) ---
    front_spans = {
        13: (10, 18),
        14: (8, 20),
        15: (7, 21),
        16: (6, 22),
        17: (6, 22),
        18: (6, 22),
        19: (6, 22),
        20: (6, 22),
        21: (6, 22),
        22: (6, 22),
        23: (6, 22),
        24: (6, 22),
        25: (7, 21),
        26: (8, 20),
        27: (9, 19),
    }
    for y, (x0, x1) in front_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 13:
                cv.set(x, y, soil[1])
            elif x == x1 or y == 27:
                cv.set(x, y, soil[0])
            elif y <= 15:
                cv.set(x, y, P["cream"][6] if x < 15 else P["cream"][4])
            elif x <= x0 + 3:
                cv.set(x, y, P["cream"][5])
            elif x >= x1 - 2 or y >= 25:
                cv.set(x, y, straw[2])
            else:
                cv.set(x, y, P["cream"][4] if (x + y) % 2 == 0 else straw[3])

    # Organic elliptical rolled burlap cuff + 6px-deep green coffee bean mound (y=14..19)
    bean_rows = {
        14: (10, 18),
        15: (9, 19),
        16: (8, 20),
        17: (8, 20),
        18: (9, 19),
        19: (10, 18),
    }
    bean_cluster = [
        (mid[6], mid[5], moss[4], mid[5], mid[4]),
        (mid[5], mid[6], mid[4], moss[3], mid[5]),
        (moss[4], mid[4], mid[5], mid[6], moss[3]),
    ]
    for y, (bx0, bx1) in bean_rows.items():
        row_pat = bean_cluster[y % 3]
        for x in range(bx0, bx1 + 1):
            bc = row_pat[(x + (y // 2) * 2) % 5]
            if x >= bx1 - 1 and y >= 17:
                bc = mid[3]
            cv.set(x, y, bc)
        # Rolled cuff inner lip shadow/highlight below beans
        if y == 19:
            cv.hline(bx0, bx1, 20, P["cream"][5])
            cv.hline(bx0 + 1, bx1 - 1, 21, straw[2])

    # Stamped coffee emblem on front open sack belly
    cv.hline(10, 17, 23, P["teal"][2])
    cv.hline(11, 16, 25, P["red"][3])

    # --- 4) Rounded Carved Hardwood Coffee Scoop with Turned Handle (x=19..29, y=19..27) ---
    fw = P["floorwood"]
    scoop_spans = {19: (21, 24), 20: (20, 25), 21: (19, 25), 22: (19, 26), 23: (20, 26), 24: (21, 25)}
    for y, (sx0, sx1) in scoop_spans.items():
        for x in range(sx0, sx1 + 1):
            if y == 19 or x == sx0:
                cv.set(x, y, wood[1])
            elif y == 24 or x == sx1:
                cv.set(x, y, wood[0])
            elif y == 20:
                cv.set(x, y, fw[5])
            else:
                cv.set(x, y, fw[4] if x < 23 else fw[3])
    # Scooped green beans nestled in wooden scoop cavity
    cv.set(21, 21, mid[6])
    cv.set(22, 21, mid[5])
    cv.set(23, 21, wood[2])
    cv.set(21, 22, mid[5])
    cv.set(22, 22, moss[4])
    cv.set(23, 22, mid[4])
    # Turned diagonal wooden handle (x=25..29, y=23..27)
    cv.set(26, 23, fw[5])
    cv.set(27, 24, fw[5])
    cv.set(28, 25, fw[4])
    cv.set(26, 24, fw[3])
    cv.set(27, 25, fw[3])
    cv.set(28, 26, wood[1])
    cv.set(29, 25, wood[0])

    cv.validate("mo2k-c05-burlap-bean-sacks")
    return cv.img


# ==============================================================================
# 5. mo2k-c05-bean-hopper-wall (2x2 -> 32x32, Class B)
# Four clear acrylic gravity coffee-bean dispensers filled with light-to-dark roasted beans mounted on wood
# ==============================================================================
def gen_bean_hopper_wall() -> Image.Image:
    cv = Canvas(32, 32)
    cedar, wood, dw = P["cedar"], P["wood"], P["darkwood"]
    gl, st, kuro, yel = P["glass"], P["steel"], P["kuro"], P["yellow"]
    sh = P["asphalt"][1]

    # Wall/counter drop shadow
    cv.hline(3, 30, 30, sh)

    # Mounted Walnut/Oak Backboard (x=2..29, y=2..29) - FormClass B slim wall mount + catch tray
    cv.hline(3, 28, 2, wood[1])
    cv.rect(3, 3, 28, 4, cedar[5])
    cv.hline(3, 28, 5, wood[2])
    cv.rect(3, 6, 28, 24, wood[3])
    for sx in (9, 15, 16, 22):
        cv.vline(sx, 6, 24, wood[2])
    cv.vline(2, 3, 28, wood[1])
    cv.vline(29, 3, 28, wood[0])

    # Lower 3/4 Wooden Drip & Scale Catch Ledge (y=25..29)
    cv.rect(3, 25, 28, 27, cedar[4])
    cv.hline(3, 28, 25, cedar[5])
    cv.hline(3, 28, 28, wood[3])
    cv.hline(2, 29, 29, wood[0])
    for gx in (4, 10, 17, 23):
        cv.hline(gx, gx + 4, 26, st[3])
        cv.set(gx + 1, 26, st[5])
        cv.set(gx + 3, 26, st[5])

    # 4 Clear Acrylic Cylindrical Gravity Hoppers (Light -> Medium -> Full City -> French Dark)
    hoppers = [
        (4,  9,  [cedar[6], cedar[5], P["floorwood"][4], cedar[3]], yel[4]),
        (10, 8,  [P["cha"][6], P["cha"][5], P["floorwood"][3], wood[3]], P["orange"][4]),
        (17, 10, [wood[5], wood[4], wood[3], dw[3]], P["red"][4]),
        (23, 8,  [dw[5], dw[3], dw[2], dw[0]], P["navy"][4]),
    ]

    for hx, fy, bcols, tag_c in hoppers:
        # 3px 3/4 elliptical hopper lid (y=4..6)
        cv.set(hx + 2, 3, yel[4])
        cv.hline(hx + 1, hx + 3, 4, kuro[3])
        cv.hline(hx, hx + 4, 5, kuro[2])
        cv.set(hx + 1, 5, kuro[4])
        cv.hline(hx, hx + 4, 6, kuro[1])

        # Clear acrylic cylinder headspace above beans (y=7..fy-1)
        for y in range(7, fy):
            cv.set(hx, y, gl[4])
            cv.set(hx + 1, y, gl[6])
            cv.set(hx + 2, y, gl[3])
            cv.set(hx + 3, y, gl[2])
            cv.set(hx + 4, y, st[2])

        # Elliptical top meniscus of roasted coffee beans inside tube
        cv.hline(hx + 1, hx + 3, fy, bcols[0])
        cv.set(hx, fy, bcols[1])
        cv.set(hx + 4, fy, bcols[2])

        # Smooth cylindrical roast gradient + natural bean pockets (zero checkerboard!)
        for y in range(fy + 1, 20):
            cv.set(hx, y, bcols[1])
            cv.set(hx + 1, y, bcols[0] if y % 2 == 0 else bcols[1])
            cv.set(hx + 2, y, bcols[1] if (y % 3 != 0) else bcols[2])
            cv.set(hx + 3, y, bcols[2] if (y % 3 != 1) else bcols[3])
            cv.set(hx + 4, y, bcols[3])
        # Subtle acrylic specular glint streak near upper-left of cylinder
        cv.set(hx + 1, fy + 1, P["coolwhite"][5])
        cv.set(hx + 1, fy + 2, gl[5])
        cv.set(hx + 1, fy + 5, gl[5])

        # Roast color ID collar band (y=20)
        cv.hline(hx, hx + 4, 20, st[4])
        cv.hline(hx + 1, hx + 3, 20, tag_c)

        # Tapered stainless gravity funnel + pull-handle spout (y=21..24)
        cv.hline(hx + 1, hx + 3, 21, st[5])
        cv.set(hx + 3, 21, st[2])
        cv.hline(hx + 1, hx + 3, 22, st[4])
        cv.set(hx + 1, 22, st[6])
        cv.set(hx + 2, 23, st[3])
        cv.set(hx + 2, 22, kuro[1])
        cv.set(hx + 3, 22, yel[4])
        cv.set(hx + 2, 24, kuro[0])

    cv.validate("mo2k-c05-bean-hopper-wall")
    return cv.img


# ==============================================================================
# 6. mo2k-c05-jam-honey-rack (2x2 -> 32x32, Class A)
# Rustic wooden tiered bakery shelf stocked with jewel-toned strawberry jam, honey, and lemon curd jars
# ==============================================================================
def draw_preserve_jar(
    cv: Canvas,
    x0: int,
    y_bot: int,
    jam_ramp: list[tuple[int, int, int, int]],
    lid_a: tuple[int, int, int, int],
    lid_b: tuple[int, int, int, int],
) -> None:
    """Draw a 5px-wide squat jewel-toned glass preserve jar with cloth/brass lid & clean belly label."""
    y_top = y_bot - 5
    # Bonnet / screw lid (2px)
    cv.hline(x0 + 1, x0 + 3, y_top, lid_a)
    cv.set(x0 + 2, y_top, lid_b)
    cv.hline(x0, x0 + 4, y_top + 1, lid_b)
    cv.set(x0 + 1, y_top + 1, lid_a)
    cv.set(x0 + 3, y_top + 1, lid_a)
    # Jewel-toned glass jar body (4px tall: y_top+2 .. y_bot)
    for y in range(y_top + 2, y_bot + 1):
        cv.set(x0, y, jam_ramp[min(len(jam_ramp) - 1, 3)])
        cv.set(x0 + 1, y, jam_ramp[min(len(jam_ramp) - 1, 5)])
        cv.set(x0 + 2, y, jam_ramp[min(len(jam_ramp) - 1, 4)])
        cv.set(x0 + 3, y, jam_ramp[max(0, min(len(jam_ramp) - 1, 3))])
        cv.set(x0 + 4, y, jam_ramp[max(0, min(len(jam_ramp) - 1, 1))])
    # Crisp 1px glass shoulder glint separated by rich jam tone from centered lower label
    cv.set(x0 + 1, y_top + 2, P["white"][6])
    cv.hline(x0 + 1, x0 + 3, y_bot - 1, P["cream"][6])
    cv.set(x0 + 3, y_bot - 1, P["cream"][4])


def gen_jam_honey_rack() -> Image.Image:
    cv = Canvas(32, 32)
    cedar, wood, dw = P["cedar"], P["wood"], P["darkwood"]
    wh, yel = P["white"], P["yellow"]
    sh = P["asphalt"][1]

    # Contact shadow
    cv.hline(3, 30, 31, sh)

    # Rustic pine bakery shelf box (x=2..29, y=2..30) - straight vertical outer cheeks
    cv.hline(3, 28, 2, wood[1])
    cv.set(2, 3, wood[1])
    cv.set(29, 3, wood[0])

    # Class A 5px deep flat rustic pine top crown (y=3..7) + 1px front lip (y=8)
    cv.rect(3, 3, 28, 7, cedar[4])
    cv.rect(3, 3, 19, 5, cedar[5])
    cv.hline(6, 15, 4, cedar[3])
    cv.hline(18, 26, 6, cedar[3])
    cv.hline(3, 25, 8, cedar[6])   # bright 1px front lip
    cv.hline(26, 28, 8, cedar[5])
    cv.hline(4, 27, 9, wood[2])    # eave bar

    # Vertical side planks (x=2..4, x=27..29)
    cv.vline(2, 3, 29, wood[1])
    cv.vline(3, 8, 29, cedar[5])
    cv.vline(4, 9, 27, wood[3])

    cv.vline(27, 9, 27, wood[2])
    cv.vline(28, 8, 29, cedar[3])
    cv.vline(29, 3, 29, wood[0])

    # Warm rustic slatted interior backing
    cv.rect(5, 10, 26, 27, dw[2])
    cv.hline(5, 26, 10, dw[0])

    # --- Tier 1: Ruby Strawberry Jam, Raspberry Preserve, Wildflower Honey & Comb Honey (y=11..16) ---
    draw_preserve_jar(cv, 5, 16, P["red"], wh[6], P["red"][4])          # gingham strawberry jam
    draw_preserve_jar(cv, 11, 16, P["maple"], wh[6], P["cream"][4])     # fig/raspberry jam
    draw_preserve_jar(cv, 16, 16, P["orange"], yel[5], yel[3])          # amber honey
    draw_preserve_jar(cv, 22, 16, P["yellow"], yel[5], P["orange"][4])  # golden acacia honey
    # Tiny wooden honey dipper stick beside honey jar!
    cv.vline(21, 11, 16, cedar[5])
    cv.set(21, 11, cedar[6])

    # Rustic crate slat rail for Tier 1 (y=17..18)
    cv.hline(4, 27, 17, cedar[6])
    cv.hline(4, 27, 18, cedar[4])
    cv.hline(5, 26, 19, dw[0])

    # --- Tier 2: Sunny Lemon Curd, Orange Marmalade, Blueberry Jam & Matcha Milk Spread (y=21..26) ---
    draw_preserve_jar(cv, 5, 26, P["yellow"], wh[6], yel[4])            # lemon curd
    draw_preserve_jar(cv, 11, 26, P["orange"], wh[6], P["orange"][4])   # marmalade
    draw_preserve_jar(cv, 16, 26, P["navy"], wh[6], P["blue"][4])       # blueberry preserve
    draw_preserve_jar(cv, 22, 26, P["midori"], wh[6], P["green"][4])    # matcha/pistachio curd

    # Lower rustic crate rail & feet (y=27..30)
    cv.hline(3, 28, 27, cedar[6])
    cv.hline(3, 28, 28, cedar[4])
    cv.hline(3, 28, 29, wood[3])
    cv.hline(2, 29, 30, wood[0])
    # Center recessed kick cutout so left/right feet read crisp
    cv.hline(9, 22, 30, sh)

    cv.validate("mo2k-c05-jam-honey-rack")
    return cv.img


# ==============================================================================
# 7. mo2k-c05-vinyl-cafe-corner (2x2 -> 32x32, Class B)
# Warm walnut café music console with vintage speakers, turntable, and crate of jazz vinyls
# ==============================================================================
def gen_vinyl_cafe_corner() -> Image.Image:
    cv = Canvas(32, 32)
    wood, dw, cedar = P["wood"], P["darkwood"], P["cedar"]
    st, kuro, yel, straw = P["steel"], P["kuro"], P["yellow"], P["straw"]
    sh = P["asphalt"][1]

    # Floor contact shadow
    cv.hline(4, 29, 31, sh)

    # --- Mid-Century Walnut Console Body (x=2..29, y=9..27, legs y=28..30) ---
    cv.hline(3, 28, 9, dw[1])
    # 6px deep 3/4 walnut tabletop (y=10..15)
    cv.rect(3, 10, 28, 14, wood[3])
    cv.rect(3, 10, 18, 12, wood[4])
    cv.hline(3, 25, 15, cedar[4])  # front walnut bevel lip
    cv.hline(26, 28, 15, wood[4])
    cv.hline(3, 28, 16, dw[0])     # under-lip shadow

    # Console vertical outer cheeks
    cv.vline(2, 10, 27, dw[0])
    cv.vline(3, 15, 27, wood[3])
    cv.vline(28, 15, 27, dw[3])
    cv.vline(29, 10, 27, dw[0])

    # --- Top Left: Vintage Audiophile Turntable (x=4..17, y=5..13) ---
    # Slim transparent acrylic dust-cover rim raised slightly at back (Class B 1-2px slim!)
    cv.hline(5, 16, 5, P["glass"][5])
    cv.set(5, 6, P["glass"][6])
    cv.set(16, 6, P["glass"][4])
    # Brushed-aluminum & walnut turntable deck (x=4..17, y=7..13)
    cv.rect(4, 7, 17, 12, st[5])
    cv.vline(17, 7, 12, st[3])
    cv.hline(4, 17, 13, dw[2])     # slim plinth front
    cv.set(5, 12, yel[4])          # power strobe indicator LED
    # 12-inch Black Vinyl LP on platter (x=5..13, y=7..12)
    cv.rect(6, 7, 12, 12, kuro[1])
    cv.rect(5, 8, 13, 11, kuro[1])
    # Diagonal vinyl groove sheen!
    cv.set(6, 8, kuro[4])
    cv.set(7, 8, kuro[3])
    cv.set(11, 11, kuro[3])
    cv.set(12, 11, kuro[4])
    # Warm Blue-Note / Sunset orange center record label + silver spindle
    cv.rect(8, 9, 10, 10, P["orange"][4])
    cv.set(9, 9, st[6])
    # Silver S-shaped tonearm & headshell (x=14..16, y=8..11)
    cv.set(15, 8, st[3])
    cv.vline(15, 9, 10, st[6])
    cv.set(14, 11, kuro[2])

    # --- Top Right: Wooden Crate of Jazz Vinyl LPs (x=19..27, y=3..13) ---
    # Peeking colorful back LP record jackets (3/4 stepped depth)
    cv.hline(20, 26, 3, yel[4])
    cv.hline(20, 26, 4, P["red"][4])
    cv.hline(19, 26, 5, P["white"][6])  # crisp record sleeve top edges
    # Front iconic Blue-Note Jazz LP Cover (x=19..26, y=6..10)
    cv.rect(19, 6, 26, 10, P["blue"][3])
    cv.vline(19, 6, 10, P["blue"][4])
    cv.hline(20, 24, 6, P["cream"][6])  # bold album typography
    cv.rect(22, 7, 24, 9, P["orange"][4])  # warm sax/circle art
    cv.set(21, 8, P["blue"][5])
    # Wooden vinyl crate front & sides holding the LPs (x=19..27, y=8..13)
    cv.vline(19, 8, 13, cedar[5])
    cv.vline(27, 7, 13, wood[2])
    cv.rect(19, 10, 27, 13, cedar[4])
    cv.hline(19, 26, 10, cedar[6])      # bright top slat of crate front
    cv.hline(19, 27, 12, wood[3])       # slat gap

    # --- Console Lower Front: Dual Vintage Woven Cane Speakers + Tube VU Amp (y=17..27) ---
    cv.rect(4, 17, 27, 26, dw[1])
    cv.hline(3, 28, 27, dw[0])

    # Left & Right Vintage Woven Speaker Grilles (x=4..10 and x=21..27, y=17..26)
    for sx0 in (4, 21):
        for y in range(17, 27):
            for x in range(sx0, sx0 + 7):
                # Subtle dark woofer circle behind woven cane grille!
                dist = (x - (sx0 + 3)) ** 2 + (y - 22) ** 2
                if dist <= 5:
                    c = straw[2] if (x + y) % 2 == 0 else P["cream"][1]
                else:
                    c = straw[4] if (x + y) % 2 == 0 else straw[3]
                cv.set(x, y, c)
        # Tiny brass Hi-Fi emblem badge at bottom-right of speaker cloth
        cv.set(sx0 + 5, 25, yel[4])

    # Center Tube Amplifier + Vertical Vinyl Storage Cubby (x=12..19, y=17..26)
    # Brushed-silver stereo amp faceplate (y=17..20)
    cv.rect(12, 17, 19, 20, st[4])
    cv.hline(12, 19, 17, st[5])
    # Dual glowing warm-amber analog VU meters!
    cv.rect(13, 18, 14, 19, yel[5])
    cv.set(14, 19, P["orange"][4])
    cv.rect(17, 18, 18, 19, yel[5])
    cv.set(18, 19, P["orange"][4])
    # Rotary silver knobs
    cv.set(13, 20, st[6])
    cv.set(15, 20, kuro[1])
    cv.set(18, 20, st[6])

    # Lower vinyl LP spine cubby (y=21..26)
    cv.rect(12, 21, 19, 26, dw[0])
    spine_cols = [P["red"][4], P["cream"][5], P["blue"][4], yel[4], P["teal"][4], P["orange"][4], P["pink"][4], P["cream"][4]]
    for i, sc in enumerate(spine_cols):
        cv.vline(12 + i, 22, 26, sc)

    # Tapered Mid-Century Walnut Legs (y=28..30)
    cv.rect(4, 28, 5, 30, wood[3])
    cv.vline(5, 28, 30, dw[1])
    cv.rect(26, 28, 27, 30, wood[2])
    cv.vline(27, 28, 30, dw[0])
    # Back legs depth offset (y=28..29, darkened - FormClass B/C cue!)
    cv.vline(7, 28, 29, dw[0])
    cv.vline(24, 28, 29, dw[0])

    cv.validate("mo2k-c05-vinyl-cafe-corner")
    return cv.img


# ==============================================================================
# 8. mo2k-c05-book-mag-cafe (2x2 -> 32x32, Class C)
# Slanted oak café magazine display wall rack showcasing colorful Kinfolk-style lifestyle periodicals
# ==============================================================================
def draw_magazine(
    cv: Canvas,
    x0: int,
    y0: int,
    bg_hi: tuple[int, int, int, int],
    bg_sh: tuple[int, int, int, int],
    head_c: tuple[int, int, int, int],
    art_c: tuple[int, int, int, int],
) -> None:
    """Draw a 5x6 curated editorial lifestyle magazine (Kinfolk/Drift/Brutus style)."""
    # 1px white page-block top edge
    cv.hline(x0, x0 + 4, y0, P["white"][6])
    # Cover background
    for y in range(y0 + 1, y0 + 6):
        for dx in range(5):
            cv.set(x0 + dx, y, bg_hi if dx < 3 else bg_sh)
    # Editorial masthead line
    cv.hline(x0 + 1, x0 + 3, y0 + 1, head_c)
    # Center cover photography square
    cv.rect(x0 + 1, y0 + 3, x0 + 3, y0 + 4, art_c)


def gen_book_mag_cafe() -> Image.Image:
    cv = Canvas(32, 32)
    cedar, wood, dw = P["cedar"], P["wood"], P["darkwood"]
    yel = P["yellow"]
    sh = P["asphalt"][1]

    # Wall/floor contact shadow
    cv.hline(3, 30, 31, sh)
    cv.vline(30, 5, 31, sh)

    # Slanted Scandinavian Oak Magazine Rack Frame (x=2..29, y=2..30) - FormClass C slim profile
    cv.hline(3, 28, 2, wood[1])
    # Slim 2px 3/4 oak top rail (y=3..4) + bright front edge (y=5)
    cv.rect(3, 3, 28, 4, cedar[5])
    cv.hline(20, 28, 4, cedar[4])
    cv.hline(3, 28, 5, cedar[6])

    # Vertical oak frame stiles
    cv.vline(2, 3, 29, wood[1])
    cv.vline(3, 5, 29, cedar[5])
    cv.vline(28, 5, 29, cedar[3])
    cv.vline(29, 3, 29, wood[0])

    # Slanted oak backboard
    cv.rect(4, 6, 27, 28, wood[2])
    for sy in (6, 14, 22):
        cv.hline(4, 27, sy, dw[1])

    # --- Row 1 Editorial Periodicals (y=6..11, ledge y=12..13) ---
    draw_magazine(cv, 5,  6, P["cream"][6], P["cream"][4], P["kuro"][1], P["cha"][4])       # Kinfolk
    draw_magazine(cv, 11, 6, P["kuro"][2], P["kuro"][1], P["white"][6], P["orange"][4])     # Drift Coffee
    draw_magazine(cv, 16, 6, P["midori"][6], P["midori"][4], P["foliage"][1], P["foliage"][3]) # Botanical
    draw_magazine(cv, 22, 6, P["coolwhite"][5], P["coolwhite"][3], P["tile"][1], P["tile"][4]) # Cereal

    # Slim oak/brass retaining rail at bottom of magazines (y=11) + lip ledge (y=12..13)
    cv.hline(4, 27, 11, cedar[4])
    cv.set(4, 11, yel[4])
    cv.set(27, 11, yel[3])
    cv.hline(3, 28, 12, cedar[6])
    cv.hline(3, 28, 13, wood[3])

    # --- Row 2 Editorial Periodicals (y=14..19, ledge y=20..21) ---
    draw_magazine(cv, 5,  14, P["brick"][6], P["brick"][4], P["cream"][6], P["wood"][2])    # Roast & Clay
    draw_magazine(cv, 11, 14, yel[5], yel[3], P["kuro"][1], P["teal"][3])                   # Brutus
    draw_magazine(cv, 16, 14, P["navy"][4], P["navy"][2], P["cream"][6], P["red"][4])       # Tokyo Cafe
    draw_magazine(cv, 22, 14, P["pink"][5], P["pink"][3], P["white"][6], P["maple"][3])     # Bake Art

    cv.hline(4, 27, 19, cedar[4])
    cv.set(4, 19, yel[4])
    cv.set(27, 19, yel[3])
    cv.hline(3, 28, 20, cedar[6])
    cv.hline(3, 28, 21, wood[3])

    # --- Row 3 Editorial Periodicals (y=22..27, ledge y=28..30) ---
    draw_magazine(cv, 5,  22, P["teal"][5], P["teal"][3], P["white"][6], yel[4])            # Coast Issue
    draw_magazine(cv, 11, 22, P["cha"][6], P["cha"][4], dw[1], P["cream"][6])               # Kraft Zine
    draw_magazine(cv, 16, 22, P["white"][6], P["white"][4], P["kuro"][2], P["blue"][4])     # Minimal Photo
    draw_magazine(cv, 22, 22, P["moss"][5], P["moss"][3], P["cream"][6], P["orange"][4])    # Slow Living

    cv.hline(4, 27, 27, cedar[4])
    cv.set(4, 27, yel[4])
    cv.set(27, 27, yel[3])
    cv.hline(3, 28, 28, cedar[6])
    cv.hline(3, 28, 29, wood[3])
    cv.hline(2, 29, 30, wood[0])

    cv.validate("mo2k-c05-book-mag-cafe")
    return cv.img


# ==============================================================================
# 9. mo2k-c05-postcard-spinner (1x2 -> 16x32, Class C)
# Countertop/floor brass wire spinning rack holding colorful illustrated indie café postcards
# ==============================================================================
def gen_postcard_spinner() -> Image.Image:
    cv = Canvas(16, 32)
    yel, wood, dw = P["yellow"], P["wood"], P["darkwood"]
    sh = P["asphalt"][1]

    # Floor/counter contact shadow
    cv.hline(4, 13, 31, sh)

    # Top Brass Loop Finial & Mini Header Badge ("POST") (y=1..4)
    cv.hline(7, 8, 1, yel[5])
    cv.rect(5, 2, 10, 3, yel[3])
    cv.rect(6, 2, 9, 3, P["cream"][6])
    cv.set(7, 2, P["red"][4])
    cv.set(8, 2, P["kuro"][2])
    cv.hline(7, 8, 4, yel[4])

    # Top Revolving Brass Wire Spider Ring (y=5)
    cv.hline(3, 12, 5, yel[4])
    cv.set(3, 5, yel[5])
    cv.set(12, 5, yel[2])

    # Center Vertical Brass Spindle (y=5..26)
    cv.vline(7, 5, 26, yel[4])
    cv.vline(8, 5, 26, yel[2])

    # 3D Side-Facing Postcard Edges on Left (x=2) & Right (x=13) Wire Wings!
    for wy0, left_c, right_c in (
        (6, P["pink"][4], P["teal"][3]),
        (12, P["cream"][5], P["orange"][3]),
        (18, P["blue"][4], P["cream"][4]),
    ):
        cv.vline(2, wy0, wy0 + 3, left_c)
        cv.set(2, wy0 + 4, yel[3])  # side wire hook
        cv.vline(13, wy0, wy0 + 3, right_c)
        cv.set(13, wy0 + 4, yel[1])

    # --- Front 2x3 Indie Illustrated Postcards in Brass Wire Pockets ---
    # Row 1 (y=6..10): Left = Latte Art Card | Right = Blue Sky Mountain Card
    cv.rect(3, 6, 6, 9, P["cream"][6])
    cv.rect(4, 7, 5, 8, wood[3])       # cute coffee cup
    cv.set(4, 6, P["red"][4])          # tiny heart steam
    cv.hline(3, 6, 10, yel[4])         # brass pocket wire

    cv.rect(9, 6, 12, 9, P["blue"][5])
    cv.set(10, 6, P["white"][6])       # fluffy cloud
    cv.hline(9, 12, 8, P["foliage"][4]) # green hill
    cv.hline(9, 12, 9, P["foliage"][3])
    cv.hline(9, 12, 10, yel[3])

    # Row 2 (y=12..16): Left = Strawberry Shortcake Card | Right = Golden Sunset Card
    cv.rect(3, 12, 6, 15, P["pink"][5])
    cv.hline(4, 5, 13, P["white"][6])
    cv.set(4, 13, P["red"][3])         # strawberry top
    cv.hline(4, 5, 14, P["cream"][5])
    cv.hline(3, 6, 16, yel[4])

    cv.rect(9, 12, 12, 15, P["orange"][4])
    cv.hline(9, 12, 12, yel[5])
    cv.set(10, 13, yel[5])             # glowing sun
    cv.hline(9, 12, 15, P["navy"][3])  # sea horizon
    cv.hline(9, 12, 16, yel[3])

    # Row 3 (y=18..22): Left = Botanical Monstera Card | Right = Starry Night Cat/Cafe Card
    cv.rect(3, 18, 6, 21, P["midori"][6])
    cv.rect(4, 19, 5, 20, P["green"][3])
    cv.set(5, 18, P["green"][4])
    cv.hline(3, 6, 22, yel[4])

    cv.rect(9, 18, 12, 21, P["navy"][2])
    cv.set(11, 18, yel[5])             # crescent moon dot
    cv.rect(10, 20, 11, 21, P["orange"][4])  # warm glowing cafe window
    cv.hline(9, 12, 22, yel[3])

    # Bottom wire spider collar (y=23)
    cv.hline(4, 11, 23, yel[3])

    # Weighted 3/4 Elliptical Walnut & Brass Turntable Base (x=3..12, y=27..30)
    cv.hline(5, 10, 26, yel[3])        # brass hub collar
    cv.set(6, 26, yel[5])
    cv.hline(4, 11, 27, wood[4])       # 3/4 top walnut disc
    cv.hline(5, 9, 27, wood[5])
    cv.hline(3, 12, 28, wood[3])
    cv.hline(4, 8, 28, cedar_hi := P["cedar"][5])
    cv.hline(3, 12, 29, yel[2])        # brass rim band
    cv.hline(4, 8, 29, yel[4])
    cv.hline(4, 11, 30, dw[0])

    cv.validate("mo2k-c05-postcard-spinner")
    return cv.img


# ==============================================================================
# 10. mo2k-c05-coffee-sample-bar (2x1 -> 32x16, Class A)
# Compact tasting counter holding 4 glass cloche domes over whole roasted beans with small flavor cards
# ==============================================================================
def gen_coffee_sample_bar() -> Image.Image:
    cv = Canvas(32, 16)
    cedar, wood, dw = P["cedar"], P["wood"], P["darkwood"]
    gl, wh, yel = P["glass"], P["white"], P["yellow"]
    sh = P["asphalt"][1]

    # Contact shadow
    cv.hline(2, 30, 15, sh)

    # --- Class A Compact Tasting Counter (x=1..30, y=3..14) ---
    # 6px deep rectangular 3/4 oak & cream-stone counter top (y=4..9), back edge y=3
    cv.hline(2, 29, 3, wood[1])
    cv.rect(2, 4, 29, 9, cedar[4])
    cv.rect(2, 4, 20, 6, cedar[5])
    # Recessed matte stone tasting runner inlay across top (x=3..28, y=5..8)
    cv.rect(3, 5, 28, 8, P["cream"][4])
    cv.hline(3, 28, 5, P["cream"][3])
    # Crisp 1px bright oak front bevel lip (y=10) + 1px under-lip eave shadow (y=11)
    cv.hline(2, 26, 10, cedar[6])
    cv.hline(27, 29, 10, cedar[5])
    cv.hline(2, 29, 11, dw[0])

    # Slatted dark-walnut front counter fascia (y=12..14) + straight vertical sides
    cv.vline(1, 4, 14, wood[1])
    cv.vline(30, 4, 14, dw[0])
    for x in range(2, 30):
        c = dw[3] if x % 2 == 0 else wood[2]
        if x > 24:
            c = dw[2] if x % 2 == 0 else dw[1]
        cv.vline(x, 12, 13, c)
    # Subtle brass trim strip along lower plinth
    cv.hline(2, 29, 14, dw[1])
    cv.hline(12, 19, 13, yel[3])

    # --- 4 Glass Cloche Aroma Domes + Roasted Beans + Small Flavor Cards ---
    # Evenly spaced 5px-wide domes at x=3..7, x=10..14, x=17..21, x=24..28
    domes = [
        (3,  [P["floorwood"][4], wood[4], wood[2]], P["pink"][4]),    # Ethiopian Floral/Berry
        (10, [wood[4], wood[3], dw[3]], yel[4]),                       # Panama Citrus/Geisha
        (17, [wood[3], dw[4], dw[2]], P["orange"][4]),                 # Colombia Caramel/Nut
        (24, [dw[4], dw[2], dw[0]], P["teal"][4]),                     # Sumatra Dark Cocoa
    ]

    for dx0, bcols, card_dot in domes:
        # Tiny round glass finial knob at y=0
        cv.set(dx0 + 2, 0, wh[6])
        # Arched clear glass bell dome (y=1..6)
        cv.hline(dx0 + 1, dx0 + 3, 1, gl[5])
        cv.set(dx0 + 1, 1, wh[6])
        for y in range(2, 6):
            cv.set(dx0, y, gl[5])
            cv.set(dx0 + 1, y, gl[6])
            cv.set(dx0 + 2, y, gl[5])
            cv.set(dx0 + 3, y, gl[4])
            cv.set(dx0 + 4, y, gl[3])
        # Bright left specular arc on glass cloche
        cv.set(dx0 + 1, 2, wh[6])

        # Richer whole roasted coffee bean mound clearly visible under clear cloche (y=3..5)
        cv.hline(dx0 + 1, dx0 + 3, 4, bcols[1])
        cv.set(dx0 + 2, 3, bcols[0])
        cv.set(dx0 + 1, 4, bcols[0])
        cv.set(dx0 + 1, 5, bcols[1])
        cv.set(dx0 + 2, 5, bcols[2])
        cv.set(dx0 + 3, 5, bcols[2])

        # Crisp white porcelain tasting saucer base (y=6)
        cv.hline(dx0, dx0 + 4, 6, wh[5])
        cv.set(dx0 + 1, 6, wh[6])
        cv.set(dx0 + 4, 6, P["coolwhite"][3])

        # Small 3x2 flavor note card right in front of each dome (y=7..8)
        cv.rect(dx0 + 1, 7, dx0 + 3, 8, wh[6])
        cv.set(dx0 + 3, 8, P["cream"][5])
        cv.set(dx0 + 1, 7, card_dot)  # color-coded flavor note dot!

    cv.validate("mo2k-c05-coffee-sample-bar")
    return cv.img


SPRITES = [
    ("mo2k-c05-bean-shelf-retail", gen_bean_shelf_retail),
    ("mo2k-c05-tumbler-display", gen_tumbler_display),
    ("mo2k-c05-tea-tin-wall", gen_tea_tin_wall),
    ("mo2k-c05-burlap-bean-sacks", gen_burlap_bean_sacks),
    ("mo2k-c05-bean-hopper-wall", gen_bean_hopper_wall),
    ("mo2k-c05-jam-honey-rack", gen_jam_honey_rack),
    ("mo2k-c05-vinyl-cafe-corner", gen_vinyl_cafe_corner),
    ("mo2k-c05-book-mag-cafe", gen_book_mag_cafe),
    ("mo2k-c05-postcard-spinner", gen_postcard_spinner),
    ("mo2k-c05-coffee-sample-bar", gen_coffee_sample_bar),
]


def build_preview_4x(rendered: list[tuple[str, Image.Image]]) -> None:
    """Render a clean 5x2 4x NEAREST inspection sheet with subtle checker & labels."""
    scale = 4
    cols = 5
    rows = 2
    cell_w = 180
    cell_h = 240
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (48, 46, 66, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sid, img) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        cx0 = pad + c * cell_w
        cy0 = pad + r * cell_h

        # Card background
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5], fill=(62, 60, 82, 255), outline=(95, 95, 112, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        ix = cx0 + (cell_w - up.width) // 2
        iy = cy0 + 20 + (180 - up.height) // 2

        # Subtle 8px checker behind sprite footprint to verify binary alpha & outline contrast
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (74, 72, 96, 255) if ((bx // 8 + by // 8) % 2 == 0) else (56, 54, 74, 255)
                draw.rectangle([ix + bx, iy + by, min(ix + up.width - 1, ix + bx + 7), min(iy + up.height - 1, iy + by + 7)], fill=chk)

        sheet.alpha_composite(up, (ix, iy))
        short_label = sid.replace("mo2k-c05-", "")
        dims = f"{img.width}x{img.height}"
        draw.text((cx0 + 10, cy0 + cell_h - 24), f"{short_label} ({dims})", fill=(238, 242, 242, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, Image.Image]] = []
    for sid, fn in SPRITES:
        img = fn()
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height})")
    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
