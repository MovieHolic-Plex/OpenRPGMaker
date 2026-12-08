#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c17_b02
네일숍·에스테틱·피부관리실·반려동물미용 10종
Blank-slate 1-Pass object-gen-v2 pixel art generator.
All opaque pixels strictly locked to fable-city.json (pv=0, av=0, #000000=0px).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_RAMPS: dict[str, list[str]] = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in RAW_RAMPS.items()
}
ALLOWED_RGB = {(r, g, b) for cols in P.values() for (r, g, b, _) in cols}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in palette"


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def box_outline(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        outline: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
        cut_corners: bool = False,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        if cut_corners:
            self.hline(x0 + 1, x1 - 1, y0, outline)
            self.hline(x0 + 1, x1 - 1, y1, outline)
            self.vline(x0, y0 + 1, y1 - 1, outline)
            self.vline(x1, y0 + 1, y1 - 1, outline)
        else:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
    ) -> None:
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, x0: int, x1: int, y: int, depth: int = 2) -> None:
        # Opaque down-right biased ground shadow
        sh_dark = P["kuro"][0]
        sh_mid = P["asphalt"][1]
        for dy in range(depth):
            c = sh_dark if dy == 0 else sh_mid
            self.hline(x0 + 1 + dy, min(self.w - 1, x1 + 1), y + dy, c)


# ---------------------------------------------------------------------------
# 1. mo2k-c17-nail-art-desk (3x2 = 48x32, Form-Class A)
# Crisp white marble-top nail-art manicure table with cushioned pink hand rest,
# glowing UV gel curing lamp, and neat brush cup
# ---------------------------------------------------------------------------
def build_nail_art_desk() -> Image.Image:
    cv = Canvas(3, 2)
    W = P["white"]
    CW = P["coolwhite"]
    PK = P["pink"]
    YL = P["yellow"]
    GL = P["glass"]
    BL = P["blue"]
    KU = P["kuro"]
    ST = P["steel"]

    # Ground shadow (down-right bias)
    cv.rect(3, 28, 46, 29, P["asphalt"][1])
    cv.hline(4, 45, 28, KU[0])

    # Kneehole recessed backdrop + technician/client pink velvet stool under desk
    cv.rect(14, 15, 33, 27, P["asphalt"][0])
    # Stool tucked inside kneehole (3/4 cushion top + gold post)
    cv.rect(20, 20, 27, 22, PK[4])
    cv.hline(20, 27, 20, PK[5])
    cv.hline(20, 27, 23, PK[2])
    cv.vline(23, 24, 27, YL[3])
    cv.vline(24, 24, 27, YL[2])
    cv.hline(21, 26, 27, YL[3])

    # Left & Right pedestal drawer cabinets (x=2..14, x=33..45, y=15..28)
    for lx, rx in [(2, 14), (33, 45)]:
        cv.box_outline(lx, 15, rx, 28, CW[0], W[4])
        # Under-eave shadow below tabletop
        cv.hline(lx + 1, rx - 1, 15, CW[1])
        cv.hline(lx + 1, rx - 1, 16, CW[2])
        # Right-side gentle shading on pedestal
        cv.vline(rx - 1, 16, 27, CW[3])
        cv.vline(lx + 1, 16, 27, W[5])
        # Two drawers with gold trim pulls
        cv.hline(lx + 2, rx - 2, 21, CW[1])
        cv.hline(lx + 2, rx - 2, 22, W[5])
        mx = (lx + rx) // 2
        cv.hline(mx - 1, mx + 1, 18, YL[4])
        cv.set(mx + 1, 19, CW[1])
        cv.hline(mx - 1, mx + 1, 25, YL[4])
        cv.set(mx + 1, 26, CW[1])
        # Gold plinth feet
        cv.rect(lx + 1, 27, lx + 2, 28, YL[3])
        cv.rect(rx - 2, 27, rx - 1, 28, YL[2])

    # Class A 3/4 White Carrara Marble Tabletop (x=2..45, y=5..14 -> 8px top plane + 1px front edge + 1px gold trim)
    cv.box_outline(2, 5, 45, 14, CW[0], W[5])
    cv.rect(3, 6, 44, 12, W[5])
    # Top-left highlight band on marble slab
    cv.hline(3, 44, 6, W[6])
    cv.vline(3, 6, 12, W[6])
    # Subtle diagonal Carrara marble veins (low-contrast coolwhite)
    veins = [
        (6, 7), (7, 8), (8, 8), (9, 9),
        (15, 6), (16, 7), (17, 7), (18, 8),
        (28, 7), (29, 8), (30, 9), (31, 9), (32, 10),
        (39, 6), (40, 7), (41, 8),
    ]
    for vx, vy in veins:
        cv.set(vx, vy, CW[3])
        cv.set(vx + 1, vy, CW[4])
    # Built-in manicure dust collector vent grid in center of marble top
    cv.rect(20, 7, 27, 8, CW[3])
    for gx in range(21, 27, 2):
        cv.set(gx, 7, CW[1])
        cv.set(gx, 8, CW[1])
    # 1px crisp front marble bevel + 1px champagne-gold fascia trim
    cv.hline(3, 44, 13, W[6])
    cv.hline(3, 44, 14, YL[3])
    cv.hline(3, 22, 14, YL[4])

    # --- Tabletop Props ---
    # 1) Glowing UV/LED Gel Curing Dome Lamp (left: x=5..14, y=4..11)
    # Shadow on marble
    cv.hline(6, 15, 12, CW[2])
    # White rounded dome housing (3/4 top + front arch)
    cv.rect(6, 4, 13, 10, W[5])
    cv.hline(7, 12, 3, CW[0])
    cv.vline(5, 5, 10, CW[0])
    cv.vline(14, 5, 10, CW[0])
    cv.set(6, 4, CW[0])
    cv.set(13, 4, CW[0])
    cv.hline(7, 12, 4, W[6])
    cv.hline(7, 12, 5, W[6])
    # Digital timer LED on dome top
    cv.rect(9, 5, 10, 5, BL[3])
    # Glowing UV curing tunnel portal facing client/tech
    cv.rect(7, 8, 12, 11, BL[4])
    cv.hline(7, 12, 7, CW[1])
    cv.hline(8, 11, 9, GL[5])
    cv.hline(8, 11, 10, GL[6])
    cv.hline(6, 13, 11, BL[5])

    # 2) Plush Pink Cushioned Manicure Arm/Hand Rest Bolster (center: x=18..29, y=9..12)
    cv.hline(19, 30, 13, CW[2])  # contact shadow
    cv.box_outline(18, 9, 29, 12, PK[1], PK[4])
    cv.hline(19, 28, 9, PK[2])
    cv.hline(19, 28, 10, PK[5])
    cv.hline(19, 28, 11, PK[4])
    cv.hline(19, 28, 12, PK[2])
    # Gold end-caps on pillow stand
    cv.vline(18, 10, 12, YL[3])
    cv.vline(29, 10, 12, YL[3])

    # 3) Neat Gold Brush Cup + Nail Brushes + Gel Polish Bottles (right: x=33..43)
    # Acetone pump bottle (x=32..34, y=6..10)
    cv.rect(32, 7, 34, 10, GL[5])
    cv.set(32, 8, GL[6])
    cv.hline(32, 34, 6, ST[4])
    cv.set(33, 5, ST[5])
    # Two tiny gel bottles (coral & rose)
    cv.rect(36, 9, 37, 11, PK[3])
    cv.set(36, 9, PK[5])
    cv.hline(36, 37, 7, KU[1])
    cv.hline(36, 37, 8, KU[2])

    cv.rect(39, 9, 40, 11, P["red"][3])
    cv.set(39, 9, P["red"][5])
    cv.hline(39, 40, 8, W[6])

    # Gold brush cup (x=41..43, y=6..11) + fine liner brushes
    cv.rect(41, 7, 43, 11, YL[3])
    cv.vline(41, 7, 11, YL[4])
    cv.vline(43, 7, 11, YL[1])
    cv.hline(41, 43, 6, YL[2])
    # Brush stems & tips sticking up
    cv.vline(41, 3, 5, PK[4])
    cv.set(41, 2, KU[2])
    cv.vline(42, 2, 5, W[5])
    cv.set(42, 1, PK[3])
    cv.vline(43, 4, 5, KU[3])
    cv.set(43, 3, ST[5])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c17-nail-polish-wall (3x2 = 48x32, Form-Class B)
# Sleek multi-tier white salon wall organizer displaying rainbow rows of
# tiny colorful gel nail-polish bottles
# ---------------------------------------------------------------------------
def build_nail_polish_wall() -> Image.Image:
    cv = Canvas(3, 2)
    W = P["white"]
    CW = P["coolwhite"]
    KU = P["kuro"]
    YL = P["yellow"]

    # Wall drop shadow (right & bottom)
    cv.vline(46, 4, 30, CW[0])
    cv.hline(4, 46, 30, CW[0])
    cv.hline(3, 45, 29, P["ink"][1])

    # Outer sleek white wall organizer frame (x=2..45, y=2..28)
    cv.box_outline(2, 2, 45, 28, CW[0], W[4])

    # Form-Class B: 5px deep 3/4 horizontal top crown cap (y=2..6) + 1px front lip (y=6)
    cv.rect(3, 3, 44, 5, W[5])
    cv.hline(3, 44, 3, W[6])
    cv.hline(3, 44, 6, W[6])  # crisp front crown edge
    # Warm recessed LED strip glow under crown (y=7)
    cv.hline(4, 43, 7, P["cream"][6])
    cv.hline(4, 43, 8, CW[3])

    # Left & right vertical cabinet stiles (2px thick)
    cv.rect(3, 6, 4, 27, W[5])
    cv.vline(4, 7, 27, CW[2])
    cv.rect(43, 6, 44, 27, CW[3])
    cv.vline(43, 7, 27, W[5])

    # Backboard interior panel (soft cool white)
    cv.rect(5, 8, 42, 26, CW[4])

    # 3 slim acrylic/white horizontal shelf tiers (Class B: 1-2px slim shelves)
    shelf_ys = [14, 20, 26]
    for sy in shelf_ys:
        cv.hline(5, 42, sy, W[6])       # slim acrylic/white front rail
        if sy + 1 <= 27:
            cv.hline(5, 42, sy + 1, CW[1])  # subtle under-shelf shadow

    # Bottom frame ledge
    cv.hline(3, 44, 27, W[5])

    # Rainbow rows of tiny gel nail-polish bottles (each 3px wide x 5px tall)
    # Row 1 (y=9..13): Warm Pinks, Corals, Reds, Apricots, Golds (12 bottles)
    row1_ramps = [
        ("pink", 5, 3),
        ("pink", 4, 2),
        ("pink", 3, 1),
        ("red", 5, 3),
        ("red", 4, 2),
        ("red", 3, 1),
        ("maple", 4, 2),
        ("orange", 5, 3),
        ("orange", 4, 2),
        ("cream", 5, 3),
        ("yellow", 5, 3),
        ("yellow", 4, 2),
    ]
    # Row 2 (y=15..19): Mints, Greens, Teals, Sky Blues, Navies (12 bottles)
    row2_ramps = [
        ("midori", 6, 4),
        ("green", 5, 3),
        ("green", 4, 2),
        ("teal", 5, 3),
        ("teal", 4, 2),
        ("teal", 3, 1),
        ("glass", 5, 3),
        ("glass", 4, 2),
        ("blue", 5, 3),
        ("blue", 4, 2),
        ("navy", 4, 2),
        ("navy", 3, 1),
    ]
    # Row 3 (y=21..25): Nudes, Milk Whites, Taupes, Mochas + Swatch Wheels on right (10 bottles + swatch fan)
    row3_ramps = [
        ("white", 6, 4),
        ("kinari", 5, 3),
        ("kinari", 4, 2),
        ("kinari", 3, 1),
        ("stone", 5, 3),
        ("stone", 4, 2),
        ("cedar", 5, 3),
        ("cedar", 3, 1),
        ("rooftile", 3, 1),
        ("ink", 2, 0),
    ]

    def draw_bottles(y_bottom: int, specs: list[tuple[str, int, int]], cap_style: str) -> None:
        x = 6
        for idx, (rname, hi_i, sh_i) in enumerate(specs):
            ramp = P[rname]
            c_hi = ramp[hi_i]
            c_mid = ramp[max(0, (hi_i + sh_i) // 2)]
            c_sh = ramp[sh_i]
            # Bottle body (2px wide x 3px tall, with 1px gap between bottles)
            cv.set(x, y_bottom - 2, c_hi)
            cv.set(x + 1, y_bottom - 2, c_mid)
            cv.set(x, y_bottom - 1, c_mid)
            cv.set(x + 1, y_bottom - 1, c_sh)
            cv.set(x, y_bottom, c_mid)
            cv.set(x + 1, y_bottom, c_sh)
            # Tiny 1px white specular glint on left shoulder
            if rname != "white" and idx % 2 == 0:
                cv.set(x, y_bottom - 2, ramp[min(len(ramp) - 1, hi_i + 1)] if hi_i + 1 < len(ramp) else W[6])
            # Brush cap (2px tall above bottle)
            if cap_style == "black":
                cv.set(x, y_bottom - 4, KU[3])
                cv.set(x + 1, y_bottom - 4, KU[1])
                cv.set(x, y_bottom - 3, KU[2])
                cv.set(x + 1, y_bottom - 3, KU[1])
            elif cap_style == "gold":
                cv.set(x, y_bottom - 4, YL[4])
                cv.set(x + 1, y_bottom - 4, YL[2])
                cv.set(x, y_bottom - 3, YL[3])
                cv.set(x + 1, y_bottom - 3, YL[2])
            else:
                cv.set(x, y_bottom - 4, W[6])
                cv.set(x + 1, y_bottom - 4, CW[2])
                cv.set(x, y_bottom - 3, W[5])
                cv.set(x + 1, y_bottom - 3, CW[2])
            x += 3

    draw_bottles(13, row1_ramps, "white")
    draw_bottles(19, row2_ramps, "gold")
    draw_bottles(25, row3_ramps, "black")

    # Right end of Row 3 (x=36..41, y=21..25): Nail art color swatch fan/wheel
    cv.rect(37, 21, 41, 25, W[6])
    cv.set(39, 23, YL[3])  # brass ring pivot
    cv.set(37, 21, P["pink"][3])
    cv.set(39, 21, P["red"][3])
    cv.set(41, 21, P["teal"][3])
    cv.set(37, 25, P["blue"][3])
    cv.set(41, 25, P["yellow"][3])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c17-pedicure-spa-ch (2x3 = 32x48, Form-Class A)
# Plush cream leather pedicure throne chair mounted above a glowing glass-basin
# bubbling whirlpool foot-spa tub
# ---------------------------------------------------------------------------
def build_pedicure_spa_ch() -> Image.Image:
    cv = Canvas(2, 3)
    CR = P["cream"]
    KN = P["kinari"]
    W = P["white"]
    CW = P["coolwhite"]
    GL = P["glass"]
    TL = P["teal"]
    ST = P["steel"]
    YL = P["yellow"]
    CD = P["cedar"]
    PK = P["pink"]

    # Ground shadow
    cv.rect(4, 45, 29, 46, P["asphalt"][1])
    cv.hline(5, 28, 45, P["kuro"][0])

    # --- Lower Fiberglass Spa Podium & Foot-Bath Basin (x=3..28, y=23..45) ---
    # Rear podium base under chair
    cv.box_outline(4, 23, 27, 34, CW[0], W[4])
    # Forward whirlpool foot-spa tub box (Class A rectangular tub: x=3..28, y=28..45)
    cv.box_outline(3, 28, 28, 45, CW[0], W[5])
    # 3/4 wide horizontal top deck around basin (y=28..39 -> 12px deep horizontal tub deck!)
    cv.rect(4, 29, 27, 39, W[5])
    cv.hline(4, 27, 29, W[6])

    # Recessed glowing glass whirlpool basin (x=6..25, y=30..37)
    cv.box_outline(6, 30, 25, 37, GL[2], GL[4], cut_corners=True)
    # Inner rear glass basin wall (2px visible vertical inner rim)
    cv.hline(7, 24, 31, GL[3])
    cv.hline(7, 24, 32, TL[3])
    # Glowing bubbling aqua whirlpool water (y=33..36)
    cv.rect(7, 33, 24, 36, GL[5])
    cv.hline(8, 23, 34, TL[5])
    cv.hline(9, 22, 35, GL[6])
    # Sparkling whirlpool jets & foam bubbles
    for bx, by in [(9, 33), (12, 35), (15, 34), (18, 36), (21, 33), (23, 35)]:
        cv.set(bx, by, W[6])
    # Chrome whirlpool jet nozzles on inner wall
    cv.set(10, 32, ST[5])
    cv.set(21, 32, ST[5])

    # Chrome mixer faucet & sprayer at back center of basin (x=14..17, y=28..31)
    cv.rect(14, 28, 17, 29, ST[4])
    cv.vline(15, 27, 30, ST[6])
    cv.set(16, 27, ST[5])
    cv.set(13, 29, ST[5])  # hot/cold lever
    cv.set(18, 29, ST[5])

    # Cushioned blush-pink pedicure footrest pad mounted on front rim (x=10..21, y=37..39)
    cv.box_outline(10, 37, 21, 39, PK[1], PK[4])
    cv.hline(11, 20, 37, PK[5])

    # Tub front vertical apron (y=40..44) with gold trim & eave shadow
    cv.hline(4, 27, 39, W[6])      # front top edge of tub
    cv.hline(4, 27, 40, YL[3])     # boutique gold accent trim
    cv.hline(4, 16, 40, YL[4])
    cv.hline(4, 27, 41, CW[2])     # eave shadow
    cv.rect(4, 42, 27, 44, W[4])
    cv.vline(4, 41, 44, W[5])
    cv.vline(27, 41, 44, CW[2])
    # Front LED courtesy glow strip at plinth
    cv.hline(9, 22, 43, GL[5])

    # --- Upper Plush Cream Leather Throne Chair (x=4..27, y=3..28) ---
    # Tall backrest with 5px 3/4 top thickness (x=6..25, y=3..20)
    cv.box_outline(6, 3, 25, 21, CR[0], CR[4], cut_corners=True)
    # 5px horizontal top plane of plush headrest/backrest (y=4..7) + 1px bright ridge (y=7)
    cv.rect(7, 4, 24, 7, CR[5])
    cv.hline(8, 23, 4, CR[6])
    cv.hline(7, 24, 7, CR[6])
    cv.hline(7, 24, 8, CR[2])  # crease below top roll

    # Headrest pillow cushion (x=9..22, y=6..11)
    cv.box_outline(9, 6, 22, 11, KN[1], CR[5])
    cv.hline(10, 21, 7, CR[6])

    # Diamond-tufted backrest cushion (x=8..23, y=12..19)
    cv.rect(8, 12, 23, 19, CR[4])
    for ty in [14, 17]:
        for tx in [11, 15, 20]:
            cv.set(tx, ty, KN[1])
            cv.set(tx, ty - 1, CR[6])

    # Seat cushion (6px visible horizontal 3/4 seat plane: x=8..23, y=19..25 + front bolster y=25..27)
    cv.box_outline(8, 19, 23, 27, CR[0], CR[5])
    cv.rect(9, 20, 22, 24, CR[5])
    cv.hline(9, 22, 24, CR[6])  # front thigh roll highlight
    cv.hline(9, 22, 25, CR[3])
    cv.hline(9, 22, 26, KN[1])

    # Left & Right Rolled Armrests with Walnut Manicure Side Trays (5px top planes)
    # Left armrest + swing-out manicure tray (x=3..8, y=15..26)
    cv.box_outline(4, 15, 8, 26, CR[0], CR[4])
    cv.rect(5, 16, 7, 19, CR[6])  # 4px top armrest plane
    cv.box_outline(2, 18, 6, 22, CD[1], CD[4])  # walnut side tray
    cv.hline(3, 5, 19, CD[5])
    cv.set(4, 20, PK[4])  # tiny polish cup on tray

    # Right armrest + walnut tray (x=23..28, y=15..26)
    cv.box_outline(23, 15, 27, 26, CR[0], CR[3])
    cv.rect(24, 16, 26, 19, CR[5])
    cv.box_outline(25, 18, 29, 22, CD[1], CD[3])
    cv.hline(26, 28, 19, CD[4])
    cv.set(27, 20, ST[5])  # remote control

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c17-esthetic-bed (3x2 = 48x32, Form-Class A)
# Clean spa-white facial treatment bed draped with folded towel next to a
# wheeled magnifying ring-lamp and facial steamer
# ---------------------------------------------------------------------------
def build_esthetic_bed() -> Image.Image:
    cv = Canvas(3, 2)
    W = P["white"]
    CW = P["coolwhite"]
    CD = P["cedar"]
    TL = P["teal"]
    GL = P["glass"]
    ST = P["steel"]
    KU = P["kuro"]

    # Ground shadows for bed (left) and rolling steamer stand (right)
    cv.rect(3, 28, 33, 29, P["asphalt"][1])
    cv.hline(4, 32, 28, KU[0])
    cv.rect(36, 28, 46, 29, P["asphalt"][1])
    cv.hline(37, 45, 28, KU[0])

    # --- Warm Cedar/Oak Under-Bed Spa Frame & Towel Storage Shelf (x=4..31, y=19..28) ---
    # Rear legs (darker, recessed)
    cv.rect(6, 20, 7, 26, CD[1])
    cv.rect(28, 20, 29, 26, CD[1])
    # Lower wooden slatted linen shelf (x=5..30, y=23..26)
    cv.box_outline(5, 23, 30, 26, CD[0], CD[3])
    cv.hline(6, 29, 24, CD[4])
    # Stacked rolled white spa towels & aroma boxes on lower shelf
    for sx in [8, 13, 18]:
        cv.rect(sx, 21, sx + 3, 23, W[5])
        cv.hline(sx, sx + 3, 21, W[6])
        cv.vline(sx + 3, 21, 23, CW[2])
    cv.rect(24, 21, 27, 23, TL[3])
    cv.hline(24, 27, 21, TL[4])
    # Front wooden legs & apron beam (x=4..31)
    cv.rect(4, 19, 31, 21, CD[3])
    cv.hline(5, 30, 19, CD[1])  # under-mattress eave shadow
    cv.rect(4, 20, 6, 28, CD[4])
    cv.vline(4, 20, 28, CD[5])
    cv.vline(6, 20, 28, CD[2])
    cv.rect(29, 20, 31, 28, CD[3])
    cv.vline(29, 20, 28, CD[4])
    cv.vline(31, 20, 28, CD[1])

    # --- Class A Spa-White Plush Facial Treatment Mattress (x=2..33, y=7..19) ---
    # 9px deep parallel rectangular 3/4 top surface (y=7..15) + 1px front seam (y=15) + 3px side skirt (y=16..18)
    cv.box_outline(2, 7, 33, 19, CW[0], W[5])
    cv.rect(3, 8, 32, 14, W[5])
    cv.hline(3, 32, 8, W[6])
    cv.vline(3, 8, 15, W[6])
    # Crisp 1px front top edge + vertical mattress side thickness
    cv.hline(3, 32, 15, W[6])
    cv.hline(3, 32, 16, CW[4])
    cv.hline(3, 32, 17, CW[3])
    cv.hline(3, 32, 18, CW[2])
    # Subtle mattress section crease (reclining head joint at x=12)
    cv.vline(12, 8, 18, CW[3])

    # Ergonomic face-cradle head pillow on left (x=4..10, y=8..13)
    cv.box_outline(4, 8, 10, 13, CW[2], W[6])
    # Breathing hole oval in pillow center
    cv.rect(6, 10, 8, 11, CW[1])
    cv.set(6, 10, CW[2])

    # Draped boutique sage-teal spa towel runner across bed & hanging down front (x=17..26, y=7..18)
    cv.rect(17, 8, 26, 15, TL[4])
    cv.vline(17, 8, 18, TL[2])
    cv.vline(26, 8, 18, TL[2])
    cv.hline(18, 25, 8, TL[5])
    cv.hline(18, 25, 15, TL[5])  # front edge fold highlight
    # Overhanging front drape on mattress skirt
    cv.rect(18, 16, 25, 18, TL[3])
    cv.hline(17, 26, 18, TL[1])
    # Two rolled white hot facial towels resting neatly on the runner
    cv.box_outline(19, 9, 24, 11, CW[1], W[6])
    cv.box_outline(19, 11, 24, 13, CW[1], W[5])

    # --- Right: Wheeled Facial Steamer & Magnifying Ring-Lamp (x=34..46, y=2..28) ---
    # 5-star rolling caster base (x=36..45, y=25..28)
    cv.hline(37, 44, 26, ST[4])
    cv.hline(36, 45, 27, ST[2])
    for cx in [36, 40, 45]:
        cv.rect(cx, 27, cx, 28, KU[1])
    # Central white/chrome steamer stand column (x=39..42, y=12..26)
    cv.box_outline(39, 12, 42, 25, CW[0], W[5])
    cv.vline(40, 13, 24, W[6])
    # Control LEDs on steamer body
    cv.set(40, 14, TL[4])
    cv.set(41, 14, P["orange"][4])
    # Translucent glass water boiling jar mounted on side/front (x=38..43, y=16..21)
    cv.box_outline(38, 16, 43, 21, GL[2], GL[5])
    cv.hline(39, 42, 18, GL[6])  # water meniscus highlight
    cv.rect(39, 19, 42, 20, GL[4])

    # Angled ozone steamer nozzle arm reaching left toward bed head (x=33..40, y=9..11)
    cv.hline(34, 40, 10, W[5])
    cv.hline(34, 40, 11, CW[1])
    cv.rect(33, 10, 34, 11, ST[3])  # nozzle tip
    # Cohesive soft steam plume emerging directly from nozzle tip
    cv.rect(30, 9, 32, 10, CW[5])
    cv.set(31, 9, W[6])
    cv.rect(29, 8, 30, 9, CW[4])
    cv.set(29, 8, W[6])

    # Articulated Magnifying Ring-Lamp rising above & solidly anchored to column (x=35..45, y=2..13)
    cv.hline(42, 44, 12, ST[4])
    cv.hline(42, 44, 13, ST[2])
    cv.vline(44, 5, 12, ST[4])
    cv.vline(43, 5, 11, ST[2])
    # Oval 3/4 glowing LED magnifying halo head (x=35..43, y=2..6)
    cv.box_outline(35, 2, 43, 6, CW[1], W[6], cut_corners=True)
    cv.rect(37, 3, 41, 5, GL[5])  # magnifying glass lens center
    cv.set(38, 4, W[6])           # lens glint

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c17-makeup-vanity-st (3x3 = 48x48, Form-Class A)
# Pro beauty-studio makeup station with tall bulb-lit vanity mirror,
# acrylic lipstick towers, brush roll, and high director's chair
# ---------------------------------------------------------------------------
def build_makeup_vanity_st() -> Image.Image:
    cv = Canvas(3, 3)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    YL = P["yellow"]
    GL = P["glass"]
    KU = P["kuro"]
    CD = P["cedar"]
    PK = P["pink"]
    RD = P["red"]

    # Ground shadow for vanity desk & foreground director's chair
    cv.rect(4, 40, 45, 41, P["asphalt"][1])
    cv.rect(17, 45, 34, 46, P["asphalt"][1])
    cv.hline(18, 33, 45, KU[0])

    # --- Upper Hollywood Bulb-Lit Vanity Mirror (x=5..42, y=1..21) ---
    # 5px 3/4 horizontal top frame plane (y=1..5) + front lip (y=5) + eave (y=6)
    cv.box_outline(5, 1, 42, 21, CW[0], W[4])
    cv.rect(6, 2, 41, 4, CW[5])
    cv.hline(6, 41, 2, W[6])
    cv.hline(6, 41, 5, W[6])   # crisp front top edge
    cv.hline(6, 41, 6, YL[3])  # champagne gold upper trim under eave

    # Mirror outer bulb bezel (x=6..41, y=7..20)
    cv.rect(6, 7, 41, 20, W[4])
    # Reflective studio mirror glass interior (x=10..37, y=10..19)
    cv.box_outline(9, 9, 38, 19, CW[1], GL[3])
    cv.rect(10, 10, 37, 18, GL[4])
    # Diagonal soft studio reflection bands on mirror
    for ry in range(10, 19):
        for rx in range(10, 37):
            if (rx + ry) % 11 in (0, 1):
                cv.set(rx, ry, GL[5])
            elif (rx + ry) % 11 == 2:
                cv.set(rx, ry, CW[5])
            elif ry >= 16:
                cv.set(rx, ry, GL[3])

    # Warm glowing Hollywood globe bulbs around top, left, and right bezel!
    bulb_positions = (
        [(bx, 8) for bx in range(8, 41, 4)]
        + [(7, by) for by in [11, 15, 18]]
        + [(40, by) for by in [11, 15, 18]]
    )
    for bx, by in bulb_positions:
        # Warm golden halo + bright white filament core
        cv.rect(bx - 1, by - 1, bx, by, CR[5])
        cv.set(bx - 1, by - 1, W[6])
        cv.set(bx, by, YL[4])

    # --- Class A Wide Pro Makeup Vanity Table (x=3..44, y=20..40) ---
    # Left & Right white drawer legs (x=3..11 and x=36..44, y=28..40)
    cv.rect(11, 28, 36, 38, P["asphalt"][0])  # deep kneehole shadow
    for lx, rx in [(3, 11), (36, 44)]:
        cv.box_outline(lx, 28, rx, 40, CW[0], W[4])
        cv.hline(lx + 1, rx - 1, 33, CW[1])
        cv.hline(lx + 1, rx - 1, 34, W[5])
        mx = (lx + rx) // 2
        cv.hline(mx - 1, mx + 1, 31, YL[4])
        cv.hline(mx - 1, mx + 1, 37, YL[4])

    # Center slim vanity drawer apron (x=11..36, y=28..31)
    cv.box_outline(11, 28, 36, 31, CW[0], W[4])
    cv.hline(12, 35, 28, CW[1])  # under-eave shadow
    cv.hline(22, 25, 30, YL[4])

    # 7px deep parallel rectangular 3/4 tabletop (x=3..44, y=20..27)
    cv.box_outline(3, 20, 44, 27, CW[0], W[5])
    cv.rect(4, 21, 43, 25, W[5])
    cv.hline(4, 43, 21, W[6])
    cv.hline(4, 43, 26, W[6])  # bright front lip
    cv.hline(4, 43, 27, YL[3])  # gold front trim

    # --- Pro Cheongdam Makeup Props on Tabletop ---
    # 1) Left: Clear acrylic tiered lipstick & foundation tower (x=5..14, y=17..25)
    cv.box_outline(5, 18, 14, 25, GL[4], GL[6])
    # Lipsticks in ruby, rose, coral, plum
    for lx, col in [(6, RD[3]), (8, PK[3]), (10, RD[4]), (12, P["orange"][4])]:
        cv.vline(lx, 17, 19, col)
        cv.set(lx, 20, KU[2])
    # Glass foundation bottles on front row
    for fx, fcol in [(7, P["kinari"][4]), (10, P["kinari"][3]), (13, CR[4])]:
        cv.rect(fx, 22, fx + 1, 24, fcol)
        cv.set(fx, 21, KU[1])

    # 2) Center: Open 8-pan pro eyeshadow palette (x=17..26, y=21..25)
    cv.box_outline(17, 21, 26, 25, KU[0], KU[2])
    pans = [PK[4], RD[4], P["orange"][4], YL[4], CD[4], P["kinari"][4], P["teal"][4], P["blue"][4]]
    for i, pcol in enumerate(pans):
        px = 18 + (i % 4) * 2
        py = 22 + (i // 4) * 2
        cv.set(px, py, pcol)

    # 3) Right: Black leather brush cylinder & fluffy brushes + setting spray (x=32..42)
    # Setting spray bottle (x=33..35, y=19..24)
    cv.rect(33, 20, 35, 24, PK[4])
    cv.vline(33, 20, 24, PK[5])
    cv.hline(33, 35, 19, YL[4])
    cv.set(34, 18, W[6])
    # Brush holder cylinder (x=37..41, y=19..25)
    cv.rect(37, 20, 41, 25, KU[2])
    cv.vline(37, 20, 25, KU[3])
    cv.vline(41, 20, 25, KU[0])
    # Fluffy powder/contour brushes fanning out (y=15..19)
    for bx, bh, bcol in [(37, 16, CD[4]), (38, 15, P["darkwood"][3]), (39, 16, PK[4]), (40, 15, CD[5]), (41, 17, KU[3])]:
        cv.vline(bx, bh + 1, 19, KU[1])
        cv.rect(bx, bh, bx, bh + 1, bcol)

    # --- Foreground Pro High Director's Chair (x=17..32, y=25..45) ---
    # Wooden posts rising to backrest
    cv.vline(18, 25, 36, CD[4])
    cv.vline(31, 25, 36, CD[3])
    # Black canvas backrest band (x=18..31, y=26..30)
    cv.box_outline(18, 26, 31, 30, KU[0], KU[2])
    cv.hline(19, 30, 26, KU[3])
    # Crisp studio graphic bar on black canvas backrest
    cv.hline(22, 27, 28, W[5])
    # Wooden armrests (3/4 perspective: x=17..19 and x=30..32, y=31..33)
    cv.rect(17, 31, 19, 33, CD[5])
    cv.rect(30, 31, 32, 33, CD[4])
    # 4px 3/4 black canvas seat plane (x=19..30, y=33..36)
    cv.box_outline(18, 33, 31, 36, KU[0], KU[3])
    cv.hline(19, 30, 34, KU[4])
    # Tall X-frame crossed wooden director's chair legs + footrest bar (y=37..45)
    for i in range(9):
        lx = 19 + (i * 11) // 8
        rx = 30 - (i * 11) // 8
        ly = 37 + i
        cv.set(lx, ly, CD[4])
        cv.set(lx + 1, ly, CD[2])
        cv.set(rx, ly, CD[5])
        cv.set(rx - 1, ly, CD[3])
    # Vertical rear leg hints for depth
    cv.vline(19, 37, 43, CD[1])
    cv.vline(30, 37, 43, CD[1])
    # Chrome/wood footrest crossbar at y=42
    cv.hline(20, 29, 42, CD[5])
    cv.hline(20, 29, 43, CD[1])

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c17-tattoo-studio-ch (3x2 = 48x32, Form-Class A)
# Matte-black ergonomic tattoo-artist client bed paired with a red steel
# tool cart lined with ink caps, rotary pen, and flash art
# ---------------------------------------------------------------------------
def build_tattoo_studio_ch() -> Image.Image:
    cv = Canvas(3, 2)
    KU = P["kuro"]
    AS = P["asphalt"]
    ST = P["steel"]
    RD = P["red"]
    YL = P["yellow"]
    BL = P["blue"]
    GR = P["green"]
    W = P["white"]
    CR = P["cream"]

    # Ground shadows for tattoo bed & red tool cart
    cv.rect(3, 28, 31, 29, AS[1])
    cv.hline(4, 30, 28, KU[0])
    cv.rect(33, 28, 46, 29, AS[1])
    cv.hline(34, 45, 28, KU[0])

    # --- Left/Center: Matte-Black Hydraulic Tattoo Client Bed (x=2..30, y=7..28) ---
    # Heavy steel H-base & central hydraulic lift column (x=8..24, y=20..28)
    cv.rect(8, 26, 24, 27, KU[2])
    cv.hline(8, 24, 26, ST[3])
    cv.hline(7, 25, 28, KU[0])
    # Central chrome hydraulic piston + foot pump lever
    cv.rect(14, 19, 18, 26, KU[1])
    cv.rect(15, 20, 17, 25, ST[4])
    cv.vline(15, 20, 25, ST[6])
    cv.hline(19, 22, 24, ST[5])  # foot pump pedal
    # Diagonal steel support struts under bed
    for i in range(4):
        cv.set(12 - i, 22 - i, ST[2])
        cv.set(20 + i, 22 - i, ST[2])

    # Class A Matte-Black Ribbed Leather Mattress (x=2..30, y=7..19)
    # 9px deep parallel rectangular 3/4 top cushion (y=7..15) + 1px front seam (y=16) + 3px side bolster (y=17..19)
    cv.box_outline(2, 7, 30, 19, KU[0], KU[2])
    cv.rect(3, 8, 29, 15, KU[4])
    cv.hline(3, 29, 8, KU[5])
    # Subtle ergonomic horizontal bolster seam & tufted dimples on horizontal leather mattress
    cv.hline(10, 28, 11, KU[3])
    for cx in [12, 22, 26]:
        cv.set(cx, 10, KU[2])
        cv.set(cx, 13, KU[2])
    # Section seam between reclining torso & leg cushion
    cv.vline(21, 8, 18, KU[2])
    # Raised ergonomic head pillow on left (x=3..9, y=6..14)
    cv.box_outline(3, 6, 9, 14, KU[0], KU[4])
    cv.rect(4, 7, 8, 12, KU[5])
    cv.hline(4, 8, 7, KU[6])
    # Blue disposable sanitary dental-bib barrier drape + front overhang (x=14..20, y=8..18)
    cv.rect(14, 8, 20, 15, BL[3])
    cv.hline(14, 20, 8, BL[4])
    cv.hline(14, 20, 16, BL[4])
    cv.rect(14, 17, 20, 18, BL[2])
    # Crisp front top edge & dark matte side skirt
    for x in range(3, 30):
        if not (14 <= x <= 20):
            cv.set(x, 16, KU[5])
            cv.set(x, 17, KU[2])
            cv.set(x, 18, KU[1])

    # Adjustable tattoo armrest stand extending slightly in front of bed (x=9..15, y=14..26)
    cv.vline(12, 19, 26, ST[3])
    cv.hline(10, 14, 26, KU[2])
    cv.box_outline(9, 14, 15, 18, KU[0], KU[3])
    cv.hline(10, 14, 15, KU[5])

    # --- Right: Red Steel Tattoo Artist Workstation Cart (x=32..46, y=6..28, Class A) ---
    # 4 caster wheels
    for wx in [33, 44]:
        cv.rect(wx, 27, wx + 1, 28, KU[1])
        cv.set(wx, 27, ST[4])

    # Crimson-red powder-coated steel drawer chest body (x=32..45, y=12..26)
    cv.box_outline(32, 12, 45, 26, RD[0], RD[3])
    cv.vline(33, 13, 25, RD[4])
    cv.vline(44, 13, 25, RD[1])
    # 3 locking tool drawers with brushed chrome full-width pulls
    for dy in [15, 19, 23]:
        cv.hline(34, 43, dy, ST[5])
        cv.hline(34, 43, dy + 1, RD[1])

    # Clipped tattoo flash-art sheet on lower right panel (x=35..41, y=20..25)
    cv.box_outline(35, 20, 41, 25, KU[1], CR[6])
    # Micro traditional rose + dagger tattoo flash motif
    cv.rect(37, 22, 38, 23, RD[3])
    cv.set(39, 22, GR[3])
    cv.set(38, 21, KU[1])
    cv.set(38, 24, KU[1])

    # 6px deep 3/4 rubberized slate & chrome top workstation tray (x=32..45, y=6..12)
    cv.box_outline(32, 6, 45, 12, KU[0], KU[3])
    cv.hline(33, 44, 6, ST[5])   # rear stainless rim
    cv.hline(33, 44, 12, ST[6])  # front stainless rim
    cv.hline(33, 44, 13, RD[1])  # under-lip shadow

    # Tiny rainbow tattoo ink caps row (x=34..42, y=10..11)
    for ix, icol in [(34, KU[0]), (36, RD[4]), (38, YL[4]), (40, GR[4]), (42, BL[4])]:
        cv.set(ix, 10, icol)
        cv.set(ix, 11, W[5])
    # Gold & black rotary tattoo pen machine + clip cord (x=34..38, y=7..8)
    cv.hline(35, 37, 8, YL[4])
    cv.set(34, 8, ST[6])  # cartridge needle tip
    cv.set(38, 8, KU[1])
    # Green soap wash squeeze bottle on top right corner (x=42..44, y=4..9)
    cv.rect(42, 6, 44, 9, P["glass"][5])
    cv.rect(42, 7, 44, 9, GR[4])
    cv.hline(42, 44, 5, W[6])
    cv.set(42, 4, W[5])  # connected angled nozzle spout

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c17-pet-groom-table (2x2 = 32x32, Form-Class C)
# Mint-rubber-topped hydraulic pet-grooming table with stainless overhead
# restraint arm, clippers, and slicker brush
# ---------------------------------------------------------------------------
def build_pet_groom_table() -> Image.Image:
    cv = Canvas(2, 2)
    TL = P["teal"]
    ST = P["steel"]
    W = P["white"]
    CW = P["coolwhite"]
    PK = P["pink"]
    KU = P["kuro"]

    # Form-Class C Ground projection shadow showing open base legs
    cv.hline(5, 27, 29, P["asphalt"][1])
    cv.hline(6, 26, 28, KU[0])
    cv.rect(8, 25, 24, 26, P["asphalt"][1])

    # --- Open Class C Hydraulic Scissor/Z-Frame Base (y=19..28) ---
    # Rear horizontal stabilizer bar (higher & darker for 3/4 depth offset)
    cv.hline(7, 24, 24, ST[2])
    cv.hline(7, 24, 25, ST[1])
    cv.rect(7, 24, 8, 25, KU[1])
    cv.rect(23, 24, 24, 25, KU[1])

    # Rear scissor leg (darker)
    for i in range(7):
        cv.set(11 + i, 19 + i, CW[2])
        cv.set(12 + i, 19 + i, CW[1])

    # Central white hydraulic piston cylinder + foot pump pedal
    cv.box_outline(14, 20, 17, 27, CW[0], W[4])
    cv.vline(15, 21, 26, ST[5])
    cv.hline(18, 21, 26, ST[4])  # foot pedal

    # Front scissor leg (brighter, lower)
    for i in range(8):
        cv.set(20 - i, 19 + i, W[6])
        cv.set(21 - i, 19 + i, CW[3])

    # Front horizontal stabilizer bar (lower & brighter: y=27..28)
    cv.hline(6, 25, 27, W[6])
    cv.hline(6, 25, 28, CW[1])
    cv.rect(5, 27, 6, 28, KU[1])   # non-slip rubber foot caps
    cv.rect(25, 27, 26, 28, KU[1])

    # --- Mint-Rubber Pebbled Grooming Tabletop (x=3..28, y=12..19) ---
    # 6px 3/4 mint-teal rubber surface (y=12..17) + 1px chrome trim (y=18) + 1px shadow (y=19)
    cv.box_outline(3, 12, 28, 19, ST[1], TL[3])
    cv.rect(4, 13, 27, 17, TL[4])
    cv.hline(4, 27, 13, TL[5])
    # Non-slip pebbled rubber texture dots
    for py in range(14, 18, 2):
        for px in range(5 + (py % 2), 27, 3):
            cv.set(px, py, TL[3])
    # Brushed aluminum edge bumper trim
    cv.hline(4, 27, 18, ST[6])
    cv.hline(16, 27, 18, ST[5])
    cv.hline(4, 27, 19, ST[1])

    # --- Grooming Tools on Mint Tabletop ---
    # Cordless pet clippers (x=17..21, y=14..16)
    cv.hline(18, 20, 15, KU[2])
    cv.hline(18, 20, 16, KU[1])
    cv.set(17, 15, ST[6])  # chrome clipper blade
    cv.set(19, 15, PK[4])  # power switch accent

    # Pink slicker brush (x=22..26, y=13..15)
    cv.rect(23, 13, 25, 14, PK[4])
    cv.set(24, 13, ST[6])  # bristle pad glint
    cv.set(22, 15, PK[3])  # handle

    # Under-table grooming basket tray holding comb & spray (x=10..15, y=20..22)
    cv.hline(9, 14, 21, ST[4])

    # --- Overhead Stainless-Steel L-Shaped Restraint Arm (x=5..24, y=2..15) ---
    # Heavy clamp mounted on left rear edge of table
    cv.rect(5, 11, 7, 15, ST[2])
    cv.set(6, 12, ST[5])
    cv.set(4, 14, KU[2])  # tightening knob
    # Vertical chrome upright pipe (x=6..7, y=2..12)
    cv.vline(6, 2, 12, ST[6])
    cv.vline(7, 3, 12, ST[3])
    # Top horizontal overhead boom arm (x=6..24, y=2..3)
    cv.hline(6, 24, 2, ST[6])
    cv.hline(7, 24, 3, ST[3])
    cv.set(24, 2, KU[2])  # end cap

    # Two hanging pet-grooming safety loop nooses (blush pink & sky blue)
    # Main neck loop at x=13..15
    cv.set(14, 3, ST[5])  # sliding ring
    cv.vline(14, 4, 6, PK[4])
    cv.box_outline(13, 7, 15, 10, PK[3], None)
    cv.set(14, 7, PK[5])
    # Hip support loop at x=20..22
    cv.set(21, 3, ST[5])
    cv.vline(21, 4, 5, P["blue"][4])
    cv.box_outline(20, 6, 22, 9, P["blue"][3], None)

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c17-pet-spa-tub (3x2 = 48x32, Form-Class A)
# Elevated stainless-steel dog-washing salon bath tub with ramp step and
# overhead showerhead next to a glass-door pet dry-room box
# ---------------------------------------------------------------------------
def build_pet_spa_tub() -> Image.Image:
    cv = Canvas(3, 2)
    ST = P["steel"]
    W = P["white"]
    CW = P["coolwhite"]
    GL = P["glass"]
    TL = P["teal"]
    PK = P["pink"]
    CR = P["cream"]
    OR = P["orange"]
    KU = P["kuro"]

    # Ground shadows
    cv.rect(3, 28, 46, 29, P["asphalt"][1])
    cv.hline(4, 45, 28, KU[0])

    # --- Left: Elevated Brushed Stainless Pet-Grooming Spa Tub (x=2..27, y=3..28) ---
    # High splashback wall with 3px 3/4 top lip (x=2..27, y=4..9)
    cv.box_outline(2, 4, 27, 10, ST[0], ST[4])
    cv.hline(3, 26, 5, ST[6])
    cv.hline(3, 26, 6, ST[5])

    # Overhead flexible chrome showerhead arch & mixer tap (x=8..14, y=1..9)
    cv.vline(9, 2, 7, ST[5])
    cv.vline(8, 3, 7, ST[2])
    cv.hline(9, 13, 1, ST[6])
    cv.hline(10, 13, 2, ST[3])
    # Showerhead sprayer head pointing into tub
    cv.rect(12, 3, 14, 4, ST[5])
    cv.hline(12, 14, 5, GL[6])  # tiny water droplets
    # Pet shampoo & conditioner pump bottles on right corner shelf (x=21..25, y=4..8)
    cv.rect(21, 5, 22, 8, PK[4])
    cv.set(21, 4, W[6])
    cv.rect(24, 5, 25, 8, TL[4])
    cv.set(24, 4, W[6])

    # Deep 3/4 Open Rectangular Stainless Wash Basin (x=2..27, y=8..16 -> 8px deep top basin!)
    cv.box_outline(2, 8, 27, 16, ST[0], ST[3])
    # Inner rear & side walls of tub
    cv.rect(3, 9, 26, 11, ST[2])
    cv.vline(3, 9, 14, ST[4])
    cv.vline(26, 9, 14, ST[1])
    # Warm bubbly pet-spa bathwater & white suds inside basin (y=12..14)
    cv.rect(4, 12, 25, 14, GL[5])
    cv.hline(5, 24, 13, TL[5])
    for fx, fy in [(6, 12), (7, 13), (11, 12), (12, 12), (16, 13), (19, 12), (20, 13), (23, 12)]:
        cv.set(fx, fy, W[6])
    # Thick 2px front stainless tub rim (y=15..16)
    cv.hline(3, 26, 15, ST[6])
    cv.hline(3, 26, 16, ST[4])

    # Front Stainless Tub Cabinet + Walk-In Watertight Door (x=2..27, y=17..28)
    cv.box_outline(2, 17, 27, 28, ST[0], ST[4])
    cv.hline(3, 26, 17, ST[1])  # under-rim eave shadow
    cv.vline(3, 18, 27, ST[5])
    cv.vline(26, 18, 27, ST[2])
    # Watertight walk-in pet door seam on right half (x=15..24, y=18..25)
    cv.box_outline(15, 18, 24, 25, ST[1], ST[4])
    cv.vline(16, 19, 24, ST[5])
    cv.rect(22, 20, 23, 21, KU[1])  # door latch
    # Cute paw-print emblem embossed on left stainless panel (x=6..9, y=20..22)
    cv.rect(7, 21, 8, 22, ST[2])
    cv.set(6, 20, ST[2])
    cv.set(8, 19, ST[2])
    cv.set(10, 20, ST[2])

    # Non-slip mint-rubber walk-up pet ramp extending down-left in 3/4 view (x=5..15, y=23..29)
    for r in range(6):
        ry = 24 + r
        rx0 = 13 - r
        rx1 = 18 - r
        cv.hline(rx0, rx1, ry, TL[3] if r % 2 == 0 else TL[4])
        cv.set(rx0 - 1, ry, ST[5])  # left aluminum ramp rail
        cv.set(rx1 + 1, ry, ST[1])  # right aluminum ramp rail

    # --- Right: Glass-Door Smart Pet Dry-Room Cabin Box (x=29..45, y=5..28, Class A) ---
    # 6px deep parallel rectangular 3/4 top roof (x=29..45, y=5..10)
    cv.box_outline(29, 5, 45, 28, CW[0], W[5])
    cv.rect(30, 6, 44, 10, W[5])
    cv.hline(30, 44, 6, W[6])
    cv.hline(30, 44, 10, W[6])  # crisp front top edge
    # Digital control fascia bar (y=11..12)
    cv.rect(30, 11, 44, 12, CW[3])
    cv.rect(35, 11, 39, 12, KU[1])  # black OLED display
    cv.set(36, 11, TL[5])           # 38°C indicator
    cv.set(38, 11, OR[4])           # warm breeze LED
    cv.set(42, 11, PK[4])           # power touch button

    # Tempered glass front window looking into cozy warm-lit dry cabin (x=31..43, y=14..25)
    cv.box_outline(31, 14, 43, 25, CW[1], CR[4])
    # Warm gentle amber-cream interior back & side air-shower walls
    cv.rect(32, 15, 42, 22, CR[5])
    cv.hline(32, 42, 15, OR[5])     # warm ceiling diffuser glow
    # Circular air-jet holes on interior back panel
    for ax in [34, 37, 40]:
        for ay in [17, 20]:
            cv.set(ax, ay, CR[3])
    # Soft blush cushion mat on dry-room floor (y=23..24)
    cv.rect(32, 23, 42, 24, PK[4])
    cv.hline(32, 42, 23, PK[5])
    # Diagonal glass door reflection highlight + silver handle
    cv.set(33, 16, W[6])
    cv.set(34, 17, W[6])
    cv.set(33, 17, GL[6])
    cv.vline(42, 18, 21, ST[5])  # door handle
    # Lower intake vent louvers (y=26..27)
    for vx in range(32, 43, 2):
        cv.set(vx, 27, CW[1])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c17-perfume-organ (3x2 = 48x32, Form-Class A)
# Tiered amphitheater-style walnut perfumer's organ shelf gleaming with
# dozens of amber glass essential-oil bottles and scent strips
# ---------------------------------------------------------------------------
def build_perfume_organ() -> Image.Image:
    cv = Canvas(3, 2)
    WD = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    OR = P["orange"]
    YL = P["yellow"]
    RT = P["rooftile"]
    CR = P["cream"]
    W = P["white"]
    GL = P["glass"]
    KU = P["kuro"]

    # Ground shadow
    cv.rect(3, 28, 46, 29, P["asphalt"][1])
    cv.hline(4, 45, 28, KU[0])

    # --- Lower Walnut Blending Desk & Kneehole Base (x=2..45, y=15..28) ---
    # Deep kneehole shadow (x=11..36, y=23..27)
    cv.rect(11, 23, 36, 27, DW[0])
    # Left & Right walnut pedestal legs (x=2..11 and x=36..45, y=22..28)
    for lx, rx in [(2, 11), (36, 45)]:
        cv.box_outline(lx, 22, rx, 28, DW[0], WD[3])
        cv.vline(lx + 1, 23, 27, WD[5])
        cv.vline(rx - 1, 23, 27, WD[1])
        cv.hline(lx + 3, rx - 3, 25, YL[3])  # brass pull

    # Full-width 3-drawer walnut apron fascia (x=2..45, y=20..23)
    cv.box_outline(2, 20, 45, 23, DW[0], WD[3])
    cv.hline(3, 44, 20, DW[1])  # under-eave shadow
    cv.vline(16, 21, 22, DW[1])
    cv.vline(31, 21, 22, DW[1])
    for px in [9, 23, 38]:
        cv.hline(px, px + 1, 21, YL[4])  # brass cup handles

    # Class A 6px deep parallel 3/4 walnut tabletop (x=2..45, y=14..19)
    cv.box_outline(2, 14, 45, 19, DW[0], WD[5])
    cv.rect(3, 15, 44, 18, WD[5])
    cv.hline(3, 44, 19, CD[5])  # bright front walnut bevel

    # --- Stepped Amphitheater Perfumer's Organ Bottle Gallery (x=3..44, y=1..15) ---
    # Outer curved/stepped walnut riser back & side wings
    # Rear top tier (Tier 3: x=6..41, y=1..9, 4px uninterrupted 3/4 top cap y=1..4 + front edge y=5)
    cv.box_outline(6, 1, 41, 9, DW[0], WD[3])
    cv.rect(7, 2, 40, 4, WD[5])
    cv.hline(7, 40, 2, CD[5])
    cv.hline(7, 40, 4, CD[5])  # crisp front edge of top cap
    cv.hline(7, 40, 5, DW[1])  # under-eave shadow above bottle alcove

    # Middle tier step + amphitheater side wings (Tier 2: x=4..43, y=7..12)
    cv.box_outline(4, 7, 43, 12, DW[0], WD[4])
    # Left & right amphitheater stepped wings advancing forward (x=3..12 and x=35..44)
    cv.box_outline(3, 8, 12, 15, DW[0], WD[4])
    cv.hline(4, 11, 9, CD[4])
    cv.box_outline(35, 8, 44, 15, DW[0], WD[3])
    cv.hline(36, 43, 9, WD[5])

    # Lower front bottle step (Tier 1: x=11..36, y=11..15)
    cv.box_outline(11, 11, 36, 15, DW[0], WD[4])
    cv.hline(12, 35, 14, CD[4])

    # Helper to draw gleaming miniature amber essential-oil apothecary bottles
    amber_tones = [
        (OR[4], OR[2]),
        (YL[4], OR[3]),
        (RT[5], RT[3]),
        (OR[5], OR[3]),
        (YL[3], YL[1]),
    ]

    def place_amber_row(x0: int, x1: int, y_base: int, seed_offset: int) -> None:
        idx = 0
        for bx in range(x0, x1 - 1, 3):
            hi, sh = amber_tones[(idx + seed_offset) % len(amber_tones)]
            # 2px wide x 3px tall amber bottle + 1px label + 1px black dropper cap
            cv.set(bx, y_base - 2, hi)
            cv.set(bx + 1, y_base - 2, sh)
            cv.set(bx, y_base - 1, CR[6])      # tiny white fragrance label!
            cv.set(bx + 1, y_base - 1, sh)
            cv.set(bx, y_base, hi)
            cv.set(bx + 1, y_base, sh)
            cv.set(bx, y_base - 3, KU[2])      # dropper cap
            cv.set(bx + 1, y_base - 3, KU[0])
            idx += 1

    # Tier 3 rear row (y_base=8 -> caps at y=5 inside recessed alcove, leaving y=2..4 crown untouched!)
    place_amber_row(8, 40, 8, 0)
    # Tier 2 middle row (y_base=11) + left/right wings (y_base=12)
    place_amber_row(13, 35, 11, 2)
    place_amber_row(5, 11, 13, 1)
    place_amber_row(37, 43, 13, 3)
    # Tier 1 lower row (y_base=14)
    place_amber_row(13, 35, 14, 4)

    # --- Perfumer's Blending Tools on Desk Center (y=15..18) ---
    # 1) Formula notebook on left-center (x=13..18, y=16..18)
    cv.rect(13, 16, 18, 18, CR[6])
    cv.vline(15, 16, 18, CD[3])  # spine crease
    cv.set(14, 17, WD[2])        # handwritten formula lines
    cv.set(17, 17, WD[2])

    # 2) Brass precision digital scale + glass mixing beaker (x=21..25, y=15..18)
    cv.rect(21, 17, 25, 18, YL[3])
    cv.hline(22, 24, 17, P["steel"][5])
    cv.rect(22, 15, 24, 16, GL[5])
    cv.set(22, 15, W[6])
    cv.set(23, 16, YL[4])  # golden perfume accord inside beaker

    # 3) Fan of white olfactive paper blotter scent strips in brass stand (x=28..33, y=14..18)
    cv.rect(29, 17, 31, 18, YL[4])
    cv.set(28, 15, W[6])
    cv.set(29, 16, W[5])
    cv.vline(30, 14, 16, W[6])
    cv.set(31, 16, W[5])
    cv.set(32, 15, W[6])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c17-waxing-cart-spa (2x2 = 32x32, Form-Class C)
# Clean white two-tier beauty clinic rolling cart holding a dual wax-melter
# pot, wooden spatulas, and amber aroma bottles
# ---------------------------------------------------------------------------
def build_waxing_cart_spa() -> Image.Image:
    cv = Canvas(2, 2)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    ST = P["steel"]
    YL = P["yellow"]
    PK = P["pink"]
    OR = P["orange"]
    CD = P["cedar"]
    TL = P["teal"]
    KU = P["kuro"]

    # Ground shadow under 4 casters
    cv.rect(6, 28, 27, 29, P["asphalt"][1])
    cv.hline(7, 26, 28, KU[0])

    # --- Class C Open Tubular Rolling Clinic Cart Frame ---
    # Rear casters (1px higher & darker for 3/4 depth)
    cv.rect(7, 26, 8, 27, KU[1])
    cv.rect(23, 26, 24, 27, KU[1])
    # Rear vertical inner frame posts (visible between upper & lower shelves: darker coolwhite)
    cv.vline(7, 16, 23, CW[2])
    cv.vline(24, 16, 23, CW[1])

    # Lower Open Shelf Tray (5px deep 3/4 shelf plane: x=6..25, y=21..26)
    cv.box_outline(6, 21, 25, 26, CW[0], CW[4])
    cv.rect(7, 22, 24, 24, CW[4])
    cv.hline(7, 24, 25, W[6])  # bright front lip of lower tray
    cv.hline(7, 24, 26, CW[2])

    # Lower Shelf Supplies: non-woven white waxing strips stack, soothing aloe jar, rolled pink towel
    # White wax strip pack (x=8..12, y=20..24)
    cv.box_outline(8, 20, 12, 24, CW[1], W[6])
    cv.hline(9, 11, 22, TL[4])  # clinic label band
    # Soothing green-teal aloe gel jar (x=14..17, y=20..24)
    cv.rect(14, 21, 17, 24, TL[4])
    cv.vline(14, 21, 24, TL[5])
    cv.hline(14, 17, 20, W[6])  # white lid
    # Rolled pink spa towel (x=19..23, y=21..24)
    cv.box_outline(19, 21, 23, 24, PK[1], PK[4])
    cv.hline(20, 22, 22, PK[5])

    # Front vertical white/chrome tubular frame posts & curved top push handles (x=4..6, x=25..27)
    cv.vline(5, 9, 27, W[6])
    cv.vline(6, 10, 27, CW[2])
    cv.vline(25, 10, 27, W[5])
    cv.vline(26, 9, 27, CW[1])
    # Curved top side push handles (y=8..11)
    cv.set(4, 9, ST[5])
    cv.set(4, 10, ST[4])
    cv.set(5, 8, ST[6])
    cv.set(26, 8, ST[5])
    cv.set(27, 9, ST[4])
    cv.set(27, 10, ST[2])

    # Front caster wheels (lower & brighter: y=27..28)
    for wx in [5, 25]:
        cv.rect(wx, 27, wx + 1, 28, KU[2])
        cv.set(wx, 27, ST[5])

    # Upper Shelf Tray (6px deep 3/4 shelf plane: x=5..26, y=10..16)
    cv.box_outline(5, 10, 26, 16, CW[0], W[5])
    cv.rect(6, 11, 25, 14, W[5])
    cv.hline(6, 25, 11, W[6])
    cv.hline(6, 25, 15, W[6])   # front rim highlight
    cv.hline(6, 25, 16, CW[2])  # tray thickness

    # --- Upper Tray Props ---
    # 1) Dual-Pot Electric Wax Warmer / Melter Machine (x=7..16, y=6..14)
    cv.box_outline(7, 7, 16, 14, CW[0], W[5])
    cv.rect(8, 8, 15, 10, W[6])  # 3/4 top deck of wax warmer
    # Left wax pot: warm melted honey-gold soft wax
    cv.rect(8, 7, 11, 9, ST[3])
    cv.rect(9, 8, 10, 9, YL[4])
    cv.set(9, 8, YL[5])
    # Right wax pot: rose-berry hard wax
    cv.rect(12, 7, 15, 9, ST[3])
    cv.rect(13, 8, 14, 9, PK[4])
    cv.set(13, 8, PK[5])
    # Front panel of warmer (y=11..13) with two rotary heat dials & indicator LEDs
    cv.rect(8, 11, 15, 13, CW[4])
    cv.set(9, 12, KU[2])         # left dial
    cv.set(10, 12, P["green"][4])
    cv.set(13, 12, KU[2])        # right dial
    cv.set(14, 12, P["red"][4])

    # 2) Cup of wooden waxing spatulas (x=17..20, y=5..13)
    cv.box_outline(17, 9, 20, 13, CW[1], W[6])
    # Fanning birch/cedar wooden tongue-depressor spatulas
    cv.vline(17, 6, 8, CD[5])
    cv.vline(18, 5, 8, CD[6])
    cv.vline(19, 6, 8, CD[4])
    cv.set(20, 7, CD[5])

    # 3) Two amber glass pre/post-waxing aroma oil bottles (x=21..25, y=7..13)
    # Taller pump bottle
    cv.rect(21, 9, 22, 13, OR[4])
    cv.vline(22, 9, 13, OR[2])
    cv.set(21, 10, CR[6])  # tiny label
    cv.set(21, 8, KU[2])
    cv.set(21, 7, KU[3])   # pump spout
    # Dropper oil bottle
    cv.rect(23, 10, 24, 13, RT_HI := P["rooftile"][5])
    cv.vline(24, 10, 13, OR[2])
    cv.set(23, 9, KU[1])

    return cv.img


BUILDERS = {
    "mo2k-c17-nail-art-desk": build_nail_art_desk,
    "mo2k-c17-nail-polish-wall": build_nail_polish_wall,
    "mo2k-c17-pedicure-spa-ch": build_pedicure_spa_ch,
    "mo2k-c17-esthetic-bed": build_esthetic_bed,
    "mo2k-c17-makeup-vanity-st": build_makeup_vanity_st,
    "mo2k-c17-tattoo-studio-ch": build_tattoo_studio_ch,
    "mo2k-c17-pet-groom-table": build_pet_groom_table,
    "mo2k-c17-pet-spa-tub": build_pet_spa_tub,
    "mo2k-c17-perfume-organ": build_perfume_organ,
    "mo2k-c17-waxing-cart-spa": build_waxing_cart_spa,
}


def validate_strict(item_id: str, img: Image.Image, expected_w: int, expected_h: int) -> None:
    assert img.size == (expected_w * 16, expected_h * 16), (
        f"{item_id}: size {img.size} != {(expected_w * 16, expected_h * 16)}"
    )
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black at ({x},{y})"
                assert (r, g, b) in ALLOWED_RGB, (
                    f"{item_id}: palette violation {(r, g, b)} at ({x},{y})"
                )


def render_preview_4x(items: list[dict], sprites: dict[str, Image.Image]) -> None:
    scale = 4
    cols = 5
    rows = 2
    card_w = 268
    card_h = 284
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c17_b02 (Nail / Esthetic / Tattoo / Pet Grooming / Perfume) - 4x QA Sheet",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, item in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + 12)
        cy = header_h + row * (card_h + 12)

        draw.rectangle(
            [cx, cy, cx + card_w - 1, cy + card_h - 1],
            fill=(42, 40, 56, 255),
            outline=(92, 100, 128, 255),
        )

        item_id = item["id"]
        fc = item["formClass"]
        w_t, h_t = item["w"], item["h"]
        draw.text((cx + 8, cy + 6), f"{idx + 1}. {item_id}", fill=(252, 250, 244, 255), font=font)
        draw.text(
            (cx + 8, cy + 20),
            f"{w_t}x{h_t} ({w_t * 16}x{h_t * 16}px) | Class {fc}",
            fill=(164, 220, 192, 255),
            font=font,
        )

        spr = sprites[item_id]
        up = spr.resize((spr.width * scale, spr.height * scale), Image.Resampling.NEAREST)

        # Stage box centered in card
        stage_x = cx + (card_w - up.width) // 2
        stage_y = cy + 40 + (188 - up.height) // 2

        # Checkerboard stage so silhouette & floor shadow read cleanly
        for ty in range(0, up.height, 16):
            for tx in range(0, up.width, 16):
                chk = (58, 56, 72, 255) if ((tx // 16 + ty // 16) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [
                        stage_x + tx,
                        stage_y + ty,
                        min(stage_x + up.width - 1, stage_x + tx + 15),
                        min(stage_y + up.height - 1, stage_y + ty + 15),
                    ],
                    fill=chk,
                )
        # 16px*4 tile grid lines
        for gx in range(0, up.width + 1, 16 * scale):
            draw.line([stage_x + gx, stage_y, stage_x + gx, stage_y + up.height], fill=(76, 74, 90, 255))
        for gy in range(0, up.height + 1, 16 * scale):
            draw.line([stage_x, stage_y + gy, stage_x + up.width, stage_y + gy], fill=(76, 74, 90, 255))

        sheet.alpha_composite(up, (stage_x, stage_y))
        # Also composite 1x inset in bottom-right corner of card
        inset_x = cx + card_w - spr.width - 8
        inset_y = cy + card_h - spr.height - 6
        draw.rectangle(
            [inset_x - 2, inset_y - 2, inset_x + spr.width + 1, inset_y + spr.height + 1],
            fill=(58, 56, 72, 255),
            outline=(84, 76, 104, 255),
        )
        sheet.alpha_composite(spr, (inset_x, inset_y))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)
    items = catalog["batches"]["c17_b02"]["items"]
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    sprites: dict[str, Image.Image] = {}
    for item in items:
        item_id = item["id"]
        img = BUILDERS[item_id]()
        validate_strict(item_id, img, item["w"], item["h"])
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        sprites[item_id] = img
        print(f"Generated {out_path.name} ({img.width}x{img.height}, Class {item['formClass']})")

    render_preview_4x(items, sprites)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
