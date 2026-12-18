#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b02 (호텔 스위트룸·객실·룸서비스 10종)
1-Pass blank-slate pixel-art generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {k: [hex_to_rgba(c) for c in v] for k, v in data["ramps"].items()}


class Canvas:
    def __init__(self, w: int, h: int, pal: dict[str, list[tuple[int, int, int, int]]]):
        self.w = w
        self.h = h
        self.pal = pal
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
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

    def border_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
                    self.px[x, y] = c


# ---------------------------------------------------------------------------
# 1. mo2k-c16-suite-king-bed (4x3 -> 64x48, Class A)
# Opulent 5-star hotel king bed with tall cream upholstered headboard,
# crisp white duvet, navy bed runner, and four plump pillows
# ---------------------------------------------------------------------------
def draw_suite_king_bed(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(64, 48, P)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    KN = P["kinari"]
    WD = P["wood"]
    DW = P["darkwood"]
    YL = P["yellow"]
    NV = P["navy"]
    KR = P["kuro"]

    # Ground contact shadow (top-left light -> bottom-right offset)
    cv.rect(5, 44, 61, 46, KR[0])
    cv.hline(6, 60, 46, KR[1])
    cv.vline(61, 20, 45, KR[0])

    # Headboard outer walnut + brushed-brass frame (x=3..60, y=2..19)
    cv.rect(3, 2, 60, 19, DW[2])
    cv.hline(3, 60, 2, DW[0])
    cv.vline(3, 2, 19, DW[0])
    cv.vline(60, 2, 19, DW[0])

    # Class A 5px 3/4 flat top plane of headboard (y=2..6)
    cv.rect(4, 3, 59, 5, WD[5])
    cv.hline(4, 59, 3, WD[6])
    # Brushed-brass inlay bar along top plane
    cv.hline(6, 57, 4, YL[4])
    cv.hline(6, 28, 4, YL[5])
    # 1px crisp front top edge (y=6) + 1px eave crease (y=7)
    cv.hline(4, 59, 6, YL[3])
    cv.hline(4, 35, 6, YL[5])
    cv.hline(4, 59, 7, DW[1])

    # Walnut side pilasters + brass vertical trim strips (x=4..6, 57..59)
    cv.rect(4, 7, 6, 18, WD[3])
    cv.vline(5, 7, 18, WD[4])
    cv.vline(6, 7, 18, YL[3])
    cv.rect(57, 7, 59, 18, WD[2])
    cv.vline(58, 7, 18, WD[3])
    cv.vline(57, 7, 18, YL[2])

    # Cream channel-tufted upholstered headboard face (x=7..56, y=8..18)
    cv.rect(7, 8, 56, 18, CR[4])
    cv.hline(7, 56, 8, CR[6])
    cv.hline(7, 56, 9, CR[5])
    for gx in range(7, 57, 5):
        # Soft vertical channel seams + sunlit left highlight per panel
        cv.vline(gx, 8, 17, CR[2])
        if gx + 1 <= 56:
            cv.vline(gx + 1, 8, 17, CR[6])
        if gx + 4 <= 56:
            cv.vline(gx + 4, 9, 17, CR[3])
    # Subtle brass button studs across center of upholstered panels
    for bx in range(9, 55, 5):
        cv.set(bx, 11, YL[4])
        cv.set(bx, 12, CR[1])

    # Main mattress & bed box footprint (x=4..59, y=18..43) — strict vertical outer edges
    cv.rect(4, 18, 59, 43, DW[1])

    # Fitted mattress sheet deck under pillows (x=5..58, y=16..22)
    cv.rect(5, 16, 58, 22, CW[4])
    cv.vline(4, 17, 43, CW[0])
    cv.vline(59, 17, 43, CW[0])

    # Back pair of plump cream silk Euro pillows (y=12..18)
    for px0, px1 in ((8, 30), (33, 55)):
        cv.rect(px0, 13, px1, 18, CR[4])
        cv.hline(px0 + 1, px1 - 1, 12, CR[5])
        cv.hline(px0 + 2, px1 - 3, 13, CR[6])
        cv.hline(px0, px1, 11, CR[1])
        cv.vline(px0, 12, 18, CR[1])
        cv.vline(px1, 12, 18, CR[1])
        cv.hline(px0 + 1, px1 - 1, 17, CR[2])
        # Gold piping stitch
        cv.hline(px0 + 2, px1 - 2, 14, YL[5])

    # Front pair of crisp 5-star hotel white down pillows (y=15..21)
    for px0, px1 in ((9, 29), (34, 54)):
        cv.rect(px0, 16, px1, 20, W[5])
        cv.hline(px0 + 1, px1 - 1, 15, W[6])
        cv.hline(px0 + 2, px1 - 4, 16, W[6])
        cv.hline(px0 + 1, px1 - 1, 14, CW[1])
        cv.vline(px0, 15, 20, CW[2])
        cv.vline(px1, 15, 20, CW[1])
        cv.hline(px0 + 1, px1 - 1, 20, CW[3])
        cv.hline(px0 + 1, px1 - 1, 21, CW[2])
        # Plump pillow dimple crease
        cv.set(px0 + 3, 18, CW[3])
        cv.set(px1 - 3, 18, CW[3])

    # Expansive 3/4 crisp white duvet top plane (x=5..58, y=21..36)
    cv.rect(5, 21, 58, 36, W[5])
    # Turned-down crisp top sheet cuff (y=21..24) with fine navy embroidery stitch
    cv.rect(5, 21, 58, 23, W[6])
    cv.hline(6, 57, 23, NV[3])
    cv.hline(5, 58, 24, CW[2])

    # Subtle quilted down-duvet baffles on top plane (y=25..29)
    for qx in (16, 27, 37, 48):
        cv.vline(qx, 25, 29, CW[4])
        cv.vline(qx + 1, 25, 29, W[6])
    cv.hline(6, 57, 27, CW[4])
    cv.hline(6, 42, 26, W[6])

    # Tailored deep-navy hotel bed runner across lower top plane (y=30..35)
    cv.hline(5, 58, 29, CW[3])
    cv.rect(5, 30, 58, 35, NV[2])
    cv.hline(5, 58, 30, YL[4])  # Brushed-gold brocade top border
    cv.hline(5, 58, 31, NV[4])
    cv.hline(6, 44, 32, NV[3])
    cv.hline(5, 58, 34, NV[1])
    cv.hline(5, 58, 35, YL[3])  # Brushed-gold brocade bottom border
    # Subtle woven diamond motif on navy runner
    for mx in range(9, 56, 8):
        cv.set(mx, 32, YL[4])
        cv.set(mx + 1, 33, NV[4])
        cv.set(mx - 1, 33, NV[4])

    # Decorative navy & brushed-gold accent cushion nestled cleanly between front pillows (x=27..36, y=17..21)
    cv.rect(28, 18, 35, 20, NV[3])
    cv.hline(28, 35, 17, NV[1])
    cv.hline(29, 34, 18, NV[4])
    cv.vline(27, 18, 20, NV[1])
    cv.vline(36, 18, 20, NV[1])
    cv.vline(31, 18, 20, YL[4])
    cv.vline(32, 18, 20, YL[3])
    cv.hline(28, 35, 21, CW[2])

    # Crisp 1px front rounded mattress/duvet lip (y=36)
    cv.hline(5, 58, 36, W[6])
    # Front vertical overhang of duvet + runner drop on sides (y=37..40)
    cv.rect(5, 37, 58, 40, CW[3])
    cv.hline(5, 58, 37, W[4])
    cv.hline(5, 58, 40, CW[1])
    # Vertical soft linen pleats on front face
    for fx in (11, 19, 28, 36, 45, 53):
        cv.vline(fx, 37, 39, CW[2])
        cv.vline(fx + 1, 37, 39, W[5])

    # Warm walnut platform bed apron + brushed-brass accent trim (y=41..43)
    cv.rect(4, 41, 59, 43, WD[2])
    cv.hline(4, 59, 41, WD[4])
    cv.hline(5, 58, 42, YL[3])
    cv.hline(5, 34, 42, YL[4])
    cv.hline(4, 59, 43, DW[0])
    cv.vline(4, 21, 40, CW[0])
    cv.vline(59, 21, 40, CW[0])

    # Tapered brushed-brass corner feet (y=44..45)
    for lx0, lx1 in ((6, 9), (54, 57)):
        cv.rect(lx0, 44, lx1, 45, YL[2])
        cv.vline(lx0, 44, 45, YL[4])
        cv.vline(lx1, 44, 45, YL[0])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c16-roomservice-cart (2x2 -> 32x32, Class C)
# White-linen-draped hotel room-service rolling dining trolley topped with
# silver dome cloches, champagne bucket, and a red rose bud vase
# ---------------------------------------------------------------------------
def draw_roomservice_cart(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    ST = P["steel"]
    YL = P["yellow"]
    RD = P["red"]
    FL = P["foliage"]
    WD = P["wood"]
    DW = P["darkwood"]
    KR = P["kuro"]
    GL = P["glass"]

    # Ground contact shadow connecting caster wheels (Class C depth shadow)
    cv.ellipse(16.5, 28.5, 11.5, 2.2, KR[0])
    cv.hline(7, 26, 29, KR[1])

    # Back legs & rear caster wheels (higher & darker for Class C 3/4 depth)
    for bx in (8, 23):
        cv.vline(bx, 22, 26, YL[1])
        cv.rect(bx - 1, 25, bx, 27, KR[2])
        cv.set(bx, 26, ST[3])

    # Lower brass/walnut bottle & plate warming shelf (y=23..26)
    cv.rect(8, 24, 23, 25, WD[3])
    cv.hline(8, 23, 23, YL[3])
    cv.hline(8, 23, 26, DW[0])
    # Folded white linen napkins on lower shelf
    cv.rect(11, 22, 15, 24, W[3])
    cv.hline(11, 15, 22, W[5])
    cv.rect(17, 22, 20, 24, ST[3])

    # Front brass tubular legs & front swivel casters (lower & brighter)
    for fx in (6, 25):
        cv.vline(fx, 21, 27, YL[4])
        cv.vline(fx + 1, 21, 27, YL[2])
        cv.rect(fx, 27, fx + 1, 29, KR[1])
        cv.set(fx, 28, ST[5])

    # Brass push-handle loop peeking on left (x=2..4, y=11..15)
    cv.hline(2, 4, 11, YL[4])
    cv.vline(2, 11, 14, YL[3])
    cv.hline(2, 4, 14, YL[2])

    # Crisp white linen tablecloth skirt (x=4..27, y=15..23)
    cv.rect(5, 15, 26, 22, W[4])
    cv.vline(4, 13, 21, CW[1])
    cv.vline(27, 13, 21, CW[0])
    # Scalloped/pleated hotel linen drape folds
    for px in range(5, 27):
        mod = px % 4
        tone = W[5] if mod == 1 else (CW[3] if mod == 3 else W[4])
        cv.vline(px, 16, 21, tone)
        hem_y = 22 if mod in (1, 2) else 23
        cv.set(px, hem_y - 1, YL[4])  # Fine gold embroidered hem trim
        cv.set(px, hem_y, CW[1])

    # 3/4 Elliptical white-linen tabletop plane (x=4..27, y=8..16 -> 9px deep)
    cv.ellipse(15.5, 12.0, 12.0, 4.3, CW[1])
    cv.ellipse(15.5, 12.0, 11.2, 3.6, W[5])
    cv.ellipse(15.0, 11.6, 9.8, 2.8, W[6])
    cv.hline(7, 24, 15, W[6])  # Crisp sunlit front table edge
    cv.hline(6, 25, 16, CW[2])

    # --- Back-right: Gleaming silver champagne chiller bucket + tilted bottle (x=20..26, y=1..11)
    # Tilted dark-green champagne bottle neck + gold foil capsule
    cv.rect(22, 3, 24, 5, FL[1])
    cv.vline(22, 3, 5, FL[3])
    cv.rect(23, 1, 25, 2, YL[4])
    cv.set(23, 1, YL[5])
    # Bucket rim & ice cubes
    cv.rect(20, 5, 26, 11, ST[3])
    cv.hline(20, 26, 5, W[6])
    cv.hline(21, 25, 6, GL[6])  # Crushed ice sparkle
    cv.set(22, 6, W[6])
    cv.set(24, 6, GL[5])
    # Flared chrome bucket body
    cv.vline(20, 5, 11, ST[1])
    cv.vline(21, 7, 11, ST[6])
    cv.vline(22, 7, 11, ST[5])
    cv.vline(25, 7, 11, ST[2])
    cv.vline(26, 5, 11, ST[0])
    cv.hline(21, 25, 11, ST[1])
    cv.set(27, 7, YL[4])  # Brass ring handle right

    # --- Left-front: Iconic domed silver cloche on platter (x=5..15, y=4..14)
    # Silver platter rim
    cv.hline(6, 14, 13, ST[5])
    cv.hline(5, 15, 14, ST[1])
    # Domed silver cloche hemisphere
    cv.ellipse(10.0, 11.0, 4.8, 5.0, ST[3])
    cv.rect(6, 12, 14, 13, ST[3])
    # Clean bottom cut & metallic shading on dome
    cv.ellipse(9.2, 9.5, 2.8, 2.8, ST[5])
    cv.rect(8, 7, 10, 9, ST[6])
    cv.set(9, 7, W[6])
    cv.set(8, 8, W[6])
    # Dark steel contour & right shadow on dome
    for dx in range(6, 15):
        if cv.get(dx, 13)[3] > 0:
            cv.set(dx, 13, ST[5])
    cv.vline(14, 9, 12, ST[1])
    cv.vline(13, 8, 12, ST[2])
    cv.vline(6, 9, 12, ST[1])
    # Brass finial ring on top of cloche
    cv.rect(10, 4, 11, 5, YL[4])
    cv.set(10, 4, YL[5])

    # --- Center-right foreground: Petite crystal bud vase with single vivid red rose (x=16..19, y=8..14)
    cv.rect(17, 11, 18, 14, GL[5])
    cv.vline(17, 11, 14, W[6])
    cv.hline(17, 18, 14, ST[3])
    # Green rose stem & leaf
    cv.vline(17, 10, 11, FL[3])
    cv.set(16, 10, FL[5])
    # Vivid crimson rose blossom cleanly separated from champagne bucket
    cv.rect(16, 8, 18, 9, RD[3])
    cv.set(17, 7, RD[4])
    cv.set(16, 8, RD[5])
    cv.set(18, 9, RD[1])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c16-housekeep-cart (3x2 -> 48x32, Class A)
# Dark-walnut and canvas hotel housekeeping service cart neatly stacked with
# white folded towels, bedding, amenities, and laundry bag
# ---------------------------------------------------------------------------
def draw_housekeep_cart(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(48, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    KN = P["kinari"]
    WD = P["wood"]
    DW = P["darkwood"]
    YL = P["yellow"]
    NV = P["navy"]
    TL = P["teal"]
    OR = P["orange"]
    ST = P["steel"]
    KR = P["kuro"]
    SW = P["straw"]

    # Ground contact shadow
    cv.rect(4, 28, 45, 30, KR[0])
    cv.hline(6, 44, 30, KR[1])

    # 4 heavy-duty swivel caster wheels (y=27..30)
    for wx in (7, 15, 32, 40):
        cv.rect(wx, 27, wx + 2, 29, KR[2])
        cv.set(wx + 1, 28, ST[4])
        cv.hline(wx, wx + 2, 29, KR[0])

    # Full-width dark wraparound bumper deck (x=3..44, y=25..27)
    cv.rect(3, 25, 44, 27, KR[2])
    cv.hline(3, 44, 25, KR[4])
    cv.hline(3, 44, 27, KR[0])

    # --- Left hanging tan canvas laundry bag + brass push handle (x=2..10, y=6..25)
    # Brass push handle bar
    cv.hline(1, 3, 8, YL[4])
    cv.vline(1, 8, 12, YL[3])
    cv.hline(1, 3, 12, YL[2])
    # Canvas bag body (strict vertical sides x=3..10)
    cv.rect(3, 7, 10, 25, SW[3])
    cv.vline(3, 7, 25, SW[0])
    cv.vline(4, 10, 24, SW[4])
    cv.vline(9, 10, 24, SW[2])
    cv.vline(10, 7, 25, DW[0])
    # 3/4 Open top mouth of laundry bag (y=7..10) stuffed with white hotel linens
    cv.rect(4, 7, 9, 9, W[4])
    cv.hline(5, 8, 7, W[6])
    cv.hline(3, 10, 6, SW[1])
    cv.hline(4, 9, 10, SW[5])
    cv.hline(4, 9, 11, SW[1])
    # Bag vertical canvas fold & brass grommets
    cv.vline(6, 12, 23, SW[2])
    cv.vline(7, 12, 23, SW[4])
    cv.set(5, 11, YL[4])
    cv.set(8, 11, YL[4])

    # --- Right hanging navy canvas trash/liner pouch + housekeeping spray & mop (x=37..44, y=7..25)
    cv.rect(37, 8, 44, 25, NV[1])
    cv.vline(37, 8, 25, DW[0])
    cv.vline(44, 8, 25, NV[0])
    cv.vline(38, 11, 24, NV[2])
    cv.vline(42, 11, 24, NV[2])
    # 3/4 top rim of right bag (y=8..10)
    cv.rect(38, 8, 43, 10, KR[1])
    cv.hline(37, 44, 7, NV[0])
    cv.hline(38, 43, 10, NV[3])
    # Teal cleaning spray bottle & duster handle clipped on side caddy
    cv.rect(39, 4, 41, 8, TL[4])
    cv.hline(39, 42, 3, W[5])  # Spray trigger head
    cv.vline(43, 2, 8, YL[3])  # Brass/wood broom handle tip

    # --- Center Class A Dark-Walnut Cabinet Body (x=10..37, y=4..25)
    cv.rect(10, 4, 37, 25, DW[2])
    cv.vline(10, 4, 25, DW[0])
    cv.vline(37, 4, 25, DW[0])

    # Class A 7px deep 3/4 top amenity tray plane (y=4..10)
    cv.rect(11, 5, 36, 9, WD[4])
    cv.hline(10, 37, 4, DW[0])
    cv.hline(11, 36, 5, WD[5])
    # Recessed walnut organizer bays clearly showing 3/4 top plane depth
    cv.rect(12, 6, 18, 9, WD[2])
    cv.rect(20, 6, 27, 9, WD[2])
    cv.rect(29, 6, 35, 9, WD[2])
    # Left tray: neat mini shampoo, conditioner & body lotion bottles
    cv.rect(13, 4, 14, 8, TL[4])
    cv.set(13, 3, YL[4])
    cv.rect(16, 4, 17, 8, CR[5])
    cv.set(16, 3, YL[4])
    # Center tray: crisp white soap/tissue pack & gold vanity box
    cv.rect(21, 6, 23, 8, W[6])
    cv.rect(25, 6, 26, 8, YL[4])
    # Right tray: espresso/tea refill tin & cream amenity pouch
    cv.rect(30, 5, 31, 8, NV[3])
    cv.rect(33, 6, 34, 8, CR[6])

    # Crisp 1px front walnut/brass top lip (y=10) + 1px eave shadow (y=11)
    cv.hline(11, 36, 10, YL[4])
    cv.hline(11, 24, 10, YL[5])
    cv.hline(11, 36, 11, DW[0])

    # Interior shelving bays (x=12..35, y=12..24) split by center walnut divider (x=23..24)
    cv.rect(12, 12, 35, 24, DW[1])
    cv.rect(23, 12, 24, 24, WD[2])
    cv.hline(11, 36, 18, WD[3])  # Middle walnut shelf
    cv.hline(11, 36, 19, DW[0])

    # Upper-left bay (x=12..22, y=12..17): 3 thick folded fluffy white bath towels
    for ty, hi, sh in ((12, W[6], CW[3]), (14, W[5], CW[2]), (16, W[6], CW[3])):
        cv.hline(13, 21, ty, hi)
        cv.hline(13, 21, ty + 1, sh)
        cv.set(12, ty + 1, CW[1])

    # Upper-right bay (x=25..35, y=12..17): 2 stacks of rolled white hand towels
    for rx in (26, 30, 33):
        cv.rect(rx, 13, rx + 1, 14, W[6])
        cv.set(rx + 1, 14, CW[3])
        cv.rect(rx, 15, rx + 1, 17, W[5])
        cv.set(rx + 1, 16, CW[2])

    # Lower-left bay (x=12..22, y=20..24): crisp folded king bedsheets
    cv.rect(13, 20, 21, 24, W[5])
    cv.hline(13, 21, 20, W[6])
    cv.hline(13, 21, 22, CW[3])
    cv.hline(13, 21, 24, CW[2])

    # Lower-right bay (x=25..35, y=20..24): cream & navy extra suite blankets
    cv.rect(26, 20, 34, 21, CR[5])
    cv.hline(26, 34, 21, CR[3])
    cv.rect(26, 22, 34, 24, NV[3])
    cv.hline(26, 34, 22, NV[4])
    cv.hline(26, 34, 24, NV[1])

    # Walnut side stiles
    cv.vline(11, 11, 24, WD[3])
    cv.vline(36, 11, 24, WD[2])
    cv.hline(11, 36, 25, WD[3])

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c16-minibar-cabinet (2x2 -> 32x32, Class A)
# Compact dark-oak hotel room minibar credenza with glass-door mini fridge,
# espresso pod machine, electric kettle, and stemmed wine glasses
# ---------------------------------------------------------------------------
def draw_minibar_cabinet(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    ST = P["steel"]
    WD = P["wood"]
    DW = P["darkwood"]
    YL = P["yellow"]
    GL = P["glass"]
    RD = P["red"]
    GR = P["green"]
    KR = P["kuro"]
    SN = P["stone"]

    # Ground contact shadow
    cv.rect(3, 29, 30, 30, KR[0])
    cv.vline(30, 12, 29, KR[0])

    # Credenza outer dark-oak body (x=2..29, y=7..28 — strict vertical sides)
    cv.rect(2, 7, 29, 28, DW[2])
    cv.vline(2, 7, 28, DW[0])
    cv.vline(29, 7, 28, DW[0])
    cv.hline(2, 29, 7, SN[2])

    # Class A 7px deep 3/4 veined ivory-stone & brass countertop (y=7..13)
    cv.rect(3, 8, 28, 12, SN[5])
    cv.hline(3, 28, 8, SN[6])
    cv.hline(4, 22, 9, CR[6])
    # Subtle marble veining on top plane
    cv.set(11, 10, SN[4])
    cv.set(12, 11, SN[4])
    cv.set(23, 10, SN[4])
    # Crisp 1px front brass-trimmed stone edge (y=13) + 1px eave shadow (y=14)
    cv.hline(3, 28, 13, YL[4])
    cv.hline(3, 18, 13, YL[5])
    cv.hline(3, 28, 14, DW[0])

    # --- Top Props ---
    # 1) Left: Sleek espresso pod machine (x=4..10, y=2..11)
    cv.rect(4, 3, 9, 11, KR[2])
    cv.hline(4, 9, 2, ST[5])     # Chrome top brew lever plate
    cv.hline(5, 8, 3, ST[6])
    cv.vline(4, 3, 11, KR[4])
    cv.vline(9, 3, 11, KR[0])
    cv.set(5, 5, RD[4])          # Glowing red power LED
    cv.set(7, 5, GR[4])          # Ready LED
    cv.rect(6, 8, 8, 10, W[6])   # White porcelain espresso cup on drip tray
    cv.set(8, 9, CW[3])
    cv.hline(4, 9, 11, ST[3])    # Chrome drip grid

    # 2) Center: Brushed-steel electric kettle (x=12..17, y=3..11)
    cv.hline(12, 16, 11, KR[1])  # Power base
    cv.rect(12, 5, 16, 10, ST[4])
    cv.hline(13, 15, 3, KR[2])   # Lid knob
    cv.hline(12, 16, 4, ST[6])   # Elliptical top cap
    cv.vline(13, 5, 10, ST[6])   # Specular vertical highlight
    cv.vline(16, 5, 10, ST[2])
    cv.set(11, 6, ST[5])         # Pour spout on left
    cv.vline(17, 5, 9, KR[1])    # Black handle loop on right

    # 3) Right: Brass hospitality tray with 2 crystal stemmed wine glasses & pod box (x=19..27, y=3..11)
    cv.rect(19, 9, 27, 11, YL[2])
    cv.hline(19, 27, 9, YL[4])
    # Wine glass 1 (x=20..22, y=3..10)
    cv.rect(20, 3, 22, 6, GL[5])
    cv.set(20, 3, W[6])
    cv.set(21, 5, GL[3])
    cv.vline(21, 7, 9, GL[6])
    cv.hline(20, 22, 10, W[6])
    # Wine glass 2 (x=24..26, y=4..10)
    cv.rect(24, 4, 26, 7, GL[5])
    cv.set(24, 4, W[6])
    cv.set(25, 6, GL[3])
    cv.vline(25, 8, 9, GL[6])
    cv.hline(24, 26, 10, W[6])

    # --- Front Cabinet Bays (y=15..27) ---
    # Left Bay: Glass-door illuminated mini-fridge (x=4..16, y=15..26)
    cv.border_rect(4, 15, 16, 26, GL[1], KR[1])
    cv.hline(5, 15, 16, YL[4])   # Warm interior top LED wash
    cv.hline(5, 15, 21, ST[4])   # Chrome middle wire rack
    # Upper shelf drinks (soda cans & sparkling water)
    cv.rect(6, 18, 7, 20, RD[3])
    cv.set(6, 18, RD[5])
    cv.rect(9, 17, 10, 20, GL[5])
    cv.set(9, 17, W[6])
    cv.rect(12, 18, 13, 20, GR[3])
    cv.set(12, 18, GR[5])
    # Lower shelf drinks (mini wine & champagne bottles)
    cv.rect(6, 22, 7, 25, GR[2])
    cv.set(6, 22, YL[4])
    cv.rect(9, 22, 10, 25, YL[3])
    cv.set(9, 22, W[6])
    cv.rect(12, 23, 14, 25, GL[4])
    # Diagonal glass reflection glint & door handle
    cv.set(14, 17, GL[6])
    cv.set(13, 18, GL[5])
    cv.vline(15, 18, 22, ST[5])

    # Right Bay: Fluted dark-oak snack drawer + liquor cabinet door (x=18..27, y=15..26)
    cv.border_rect(18, 15, 27, 19, DW[3], DW[1])
    cv.hline(19, 26, 16, WD[3])
    cv.hline(21, 24, 17, YL[4])  # Brushed-brass drawer pull
    cv.border_rect(18, 20, 27, 26, DW[3], DW[1])
    for fx in (19, 21, 23, 25):
        cv.vline(fx, 21, 25, WD[2])
    cv.vline(19, 22, 24, YL[4])  # Brass door pull

    # Base trim & brass feet (y=28..29)
    cv.hline(2, 29, 28, DW[0])
    cv.rect(4, 28, 6, 29, YL[3])
    cv.rect(25, 28, 27, 29, YL[2])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c16-luggage-rack-hd (2x2 -> 32x32, Class C)
# Folding walnut hotel luggage rack with tan leather straps holding an open
# weekend duffel bag
# ---------------------------------------------------------------------------
def draw_luggage_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    WD = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    YL = P["yellow"]
    NV = P["navy"]
    BL = P["blue"]
    KR = P["kuro"]

    # Ground contact shadow under 4 rack feet (Class C floor projection)
    cv.rect(5, 27, 28, 29, KR[0])
    cv.hline(6, 27, 29, KR[1])

    # Rear raised walnut wall-guard backrest rail (x=5..26, y=3..7)
    cv.hline(5, 26, 3, DW[1])
    cv.hline(5, 26, 4, WD[5])
    cv.hline(5, 26, 5, WD[3])
    cv.rect(5, 3, 6, 5, YL[4])    # Brass left finial cap
    cv.rect(25, 3, 26, 5, YL[3])  # Brass right finial cap
    cv.vline(6, 5, 11, DW[2])
    cv.vline(25, 5, 11, DW[2])

    # Class C X-crossed folding walnut legs with front/back depth offset
    # Rear legs (darker, terminating higher at y=26)
    for step in range(10):
        # Back X bars on left and right sides
        ry = 17 + step
        cv.set(7 + (step // 2), ry, DW[2])
        cv.set(11 - (step // 2), ry, DW[1])
        cv.set(20 + (step // 2), ry, DW[2])
        cv.set(24 - (step // 2), ry, DW[1])
    cv.hline(7, 24, 25, DW[2])  # Rear lower stretcher dowel

    # Rack top horizontal frame & 4 tan saddle-leather webbing straps (y=11..17)
    cv.hline(4, 27, 11, WD[4])
    cv.hline(3, 28, 16, WD[5])
    cv.hline(3, 28, 17, DW[1])
    for sx in (5, 10, 21, 25):
        cv.rect(sx, 11, sx + 1, 16, CD[3])
        cv.vline(sx, 11, 16, CD[5])
        cv.set(sx, 16, YL[4])  # Brass strap rivet on front rail

    # Front X-crossed walnut legs (brighter, terminating lower at y=28)
    for step in range(12):
        fy = 17 + step
        lx_a = 4 + (step * 5) // 11
        lx_b = 9 - (step * 5) // 11
        rx_a = 22 + (step * 5) // 11
        rx_b = 27 - (step * 5) // 11
        cv.set(lx_a, fy, WD[5])
        cv.set(lx_a + 1, fy, WD[2])
        cv.set(lx_b, fy, WD[4])
        cv.set(rx_a, fy, WD[5])
        cv.set(rx_a + 1, fy, WD[2])
        cv.set(rx_b, fy, WD[4])
    # Brass pivot rivets at X intersections + front lower stretcher
    cv.set(6, 22, YL[4])
    cv.set(24, 22, YL[4])
    cv.hline(5, 26, 27, WD[3])

    # --- Open Luxury Weekend Duffel Bag sitting atop straps (x=7..24, y=5..16) ---
    # Duffel navy canvas outer shell
    cv.rect(7, 7, 24, 15, NV[2])
    cv.hline(8, 23, 6, NV[0])
    cv.vline(7, 7, 15, NV[0])
    cv.vline(24, 7, 15, NV[0])
    cv.hline(7, 24, 16, NV[0])

    # 3/4 Open unzipped mouth on top plane (x=9..22, y=6..10 -> 5px deep interior view)
    cv.rect(9, 7, 22, 10, DW[1])
    # Neatly packed crisp white dress shirt & sky-blue sweater inside
    cv.rect(10, 7, 15, 10, W[5])
    cv.hline(10, 15, 7, W[6])
    cv.hline(10, 15, 9, CW[3])
    cv.rect(16, 7, 21, 10, BL[4])
    cv.hline(16, 21, 7, BL[5])
    cv.rect(19, 8, 21, 10, CD[4])  # Tan leather dopp kit corner
    # Cognac leather collar & gleaming brass zipper teeth around open mouth
    cv.hline(8, 23, 6, CD[3])
    cv.hline(9, 22, 10, YL[4])
    cv.hline(8, 23, 11, CD[4])

    # Plump front duffel belly with cognac leather vertical straps & brass buckles
    cv.hline(8, 23, 12, NV[3])
    for bx in (11, 20):
        cv.vline(bx, 11, 15, CD[4])
        cv.vline(bx + 1, 11, 15, CD[2])
        cv.set(bx, 13, YL[4])  # Brass buckle
    # Rolled leather carry handle arching over front
    cv.hline(13, 18, 13, CD[4])
    cv.set(12, 12, CD[3])
    cv.set(19, 12, CD[3])
    cv.hline(13, 18, 14, NV[1])

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c16-bathrobe-rack (2x3 -> 32x48, Class A)
# Open-frame luxury hotel wardrobe alcove displaying two fluffy white cotton
# bathrobes on wood hangers, safe box, and hotel slippers
# ---------------------------------------------------------------------------
def draw_bathrobe_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 48, P)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    WD = P["wood"]
    DW = P["darkwood"]
    CD = P["cedar"]
    YL = P["yellow"]
    TL = P["teal"]
    ST = P["steel"]
    KR = P["kuro"]

    # Ground contact shadow
    cv.rect(3, 45, 30, 46, KR[0])
    cv.vline(30, 6, 45, KR[0])

    # Outer walnut wardrobe cabinet (x=2..29, y=2..45 — strict vertical outer edges!)
    cv.rect(2, 2, 29, 45, DW[2])
    cv.vline(2, 2, 45, DW[0])
    cv.vline(29, 2, 45, DW[0])
    cv.hline(2, 29, 2, DW[0])

    # Class A 7px deep 3/4 flat rectangular top crown plane (y=2..8)
    cv.rect(3, 3, 28, 7, WD[4])
    cv.hline(3, 28, 3, WD[6])
    cv.hline(4, 24, 4, WD[5])
    # Subtle wood grain streaks on top plane
    cv.hline(7, 14, 5, WD[3])
    cv.hline(19, 25, 6, WD[3])
    # Crisp 1px front cornice edge (y=8) + 1px under-cornice eave shadow (y=9)
    cv.hline(3, 28, 8, YL[4])
    cv.hline(3, 18, 8, YL[5])
    cv.hline(3, 28, 9, DW[0])

    # Warm backlit walnut interior alcove (x=4..27, y=10..43)
    cv.rect(4, 10, 27, 43, DW[1])
    # Side walnut vertical stiles (x=3, x=28)
    cv.vline(3, 9, 44, WD[4])
    cv.vline(28, 9, 44, WD[2])
    # Hidden warm LED cove strip glowing under top soffit (y=10)
    cv.hline(5, 26, 10, YL[4])
    cv.hline(5, 26, 11, WD[3])

    # Brushed-brass closet rod (y=12) + two cedar coat hangers
    cv.hline(4, 27, 12, YL[3])
    cv.hline(6, 20, 12, YL[5])
    for hx in (10, 21):
        cv.set(hx, 12, YL[5])
        cv.hline(hx - 2, hx + 2, 13, CD[4])
        cv.set(hx - 3, 14, CD[3])
        cv.set(hx + 3, 14, CD[3])

    # Two plush, fluffy white cotton hotel bathrobes (y=14..31)
    for rx0 in (5, 16):
        rx1 = rx0 + 10  # 5..15 and 16..26
        mid = rx0 + 5
        # Main bathrobe silhouette
        cv.rect(rx0 + 1, 15, rx1 - 1, 30, W[5])
        # Drooping plush sleeves on left & right
        cv.rect(rx0, 16, rx0 + 1, 25, W[5])
        cv.vline(rx0, 16, 25, W[6])
        cv.rect(rx1 - 1, 16, rx1, 25, CW[3])
        cv.vline(rx1, 16, 25, CW[1])
        # Fluffy shawl collar V-neck
        cv.hline(rx0 + 2, rx1 - 2, 14, W[6])
        cv.set(mid, 15, DW[2])
        cv.set(mid, 16, CW[3])
        cv.vline(mid - 1, 15, 19, W[6])
        cv.vline(mid + 1, 15, 19, CW[4])
        # Tied waist sash belt & bow (y=22..23)
        cv.hline(rx0 + 2, rx1 - 2, 22, CW[3])
        cv.hline(rx0 + 2, rx1 - 2, 23, W[6])
        cv.rect(mid - 1, 22, mid, 26, W[6])  # Hanging sash tails
        cv.vline(mid + 1, 23, 26, CW[2])
        # Lower robe skirt pleats & soft contour
        cv.vline(rx0 + 3, 24, 30, CW[3])
        cv.vline(rx1 - 3, 24, 30, CW[3])
        cv.hline(rx0 + 1, rx1 - 1, 31, CW[2])

    # Middle walnut shelf dividing robes from safe & towel cubby (y=32..33)
    cv.hline(4, 27, 32, WD[4])
    cv.hline(4, 27, 33, DW[0])
    cv.vline(17, 33, 39, WD[2])  # Center cubby divider

    # Left mid cubby (x=5..16, y=34..38): Matte-black digital hotel room safe
    cv.border_rect(5, 34, 15, 38, KR[2], KR[0])
    cv.hline(6, 14, 34, KR[4])
    cv.rect(6, 35, 9, 36, TL[4])   # Illuminated cyan LCD code screen
    cv.set(11, 36, YL[4])          # Keypad / brass lock knob
    cv.set(13, 36, ST[5])          # Chrome lever handle

    # Right mid cubby (x=18..26, y=34..38): Crisp folded spare towels + wooden brush
    cv.rect(19, 35, 25, 36, W[6])
    cv.hline(19, 25, 36, CW[3])
    cv.rect(19, 37, 25, 38, CR[5])
    cv.hline(19, 25, 38, CR[3])

    # Lower shoe shelf divider (y=39) + 3/4 visible bottom cubby floor (y=40..43)
    cv.hline(4, 27, 39, WD[4])
    cv.rect(4, 41, 27, 43, WD[2])
    # Two pairs of crisp white plush hotel slippers neatly side-by-side!
    for sx in (6, 11, 17, 22):
        cv.rect(sx, 40, sx + 3, 42, W[5])
        cv.hline(sx, sx + 3, 40, W[6])
        cv.hline(sx + 1, sx + 2, 41, CW[2])  # Open slipper arch shadow
        cv.hline(sx, sx + 3, 43, CW[1])

    # Solid walnut & brass plinth base (y=44..45)
    cv.hline(3, 28, 44, YL[3])
    cv.hline(2, 29, 45, DW[0])

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c16-suite-chaise (3x2 -> 48x32, Class A)
# Curved cream boucle hotel suite chaise lounge with bolster pillow paired
# with a petite brass-top marble drink table
# ---------------------------------------------------------------------------
def draw_suite_chaise(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(48, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    CR = P["cream"]
    KN = P["kinari"]
    WD = P["wood"]
    DW = P["darkwood"]
    YL = P["yellow"]
    NV = P["navy"]
    GL = P["glass"]
    KR = P["kuro"]

    # Ground shadows under chaise lounge and drink table
    cv.rect(4, 28, 35, 30, KR[0])
    cv.hline(5, 34, 30, KR[1])
    cv.ellipse(41.5, 28.5, 4.5, 1.8, KR[0])

    # --- Left/Center: Curved Cream Boucle Suite Chaise Lounge (x=2..35, y=4..29) ---
    # Tapered brushed-brass legs (y=26..29)
    for lx in (5, 14, 24, 32):
        cv.rect(lx, 26, lx + 1, 29, YL[3])
        cv.vline(lx, 26, 29, YL[5])

    # Warm walnut & brass base rail under cushion (x=3..34, y=25..26)
    cv.rect(3, 25, 34, 26, WD[3])
    cv.hline(4, 33, 25, YL[4])
    cv.hline(3, 34, 26, DW[0])

    # Curved wrap-around backrest along left arm and rear-left half (x=2..24, y=5..15)
    # Class A 5px thick 3/4 plush rounded top crest (y=5..9) + channel-tufted inner backrest (y=10..13)
    cv.rect(3, 5, 22, 14, CR[3])
    cv.rect(2, 7, 6, 21, CR[4])  # Left curved arm wrap
    cv.hline(4, 21, 5, KN[1])
    cv.hline(4, 21, 6, CR[5])
    cv.hline(4, 20, 7, W[6])     # Sunlit boucle top plane highlight
    cv.hline(4, 21, 8, CR[5])
    cv.hline(5, 22, 9, W[6])     # Crisp 1px front crest lip of backrest
    cv.hline(6, 22, 10, KN[2])   # Inner backrest eave crease
    # Vertical channel-tufted backrest cushions inside curve (y=10..13)
    for cx in (13, 17, 20):
        cv.vline(cx, 10, 13, KN[2])
        cv.vline(cx + 1, 10, 13, CR[5])
    # Smooth curved step-down slope on right end of backrest (x=22..25, y=7..13)
    cv.rect(22, 7, 23, 13, CR[4])
    cv.set(22, 6, KN[1])
    cv.set(23, 7, KN[1])
    cv.rect(24, 9, 25, 13, CR[3])
    cv.set(24, 8, KN[1])
    cv.vline(2, 7, 22, KN[0])
    cv.set(3, 6, KN[0])

    # Deep 3/4 daybed seat cushion top plane (x=4..34, y=13..20 -> 8px deep!)
    cv.rect(5, 13, 33, 20, CR[5])
    cv.hline(6, 33, 13, CR[6])
    cv.hline(25, 33, 12, KN[1])  # Open back edge on foot half of daybed
    cv.vline(34, 13, 24, KN[0])
    # Subtle tactile cream boucle nub weave & soft tuft dimples on top plane
    for bx in (15, 20, 30):
        cv.set(bx, 16, CR[3])
        cv.set(bx + 1, 16, W[6])
        cv.set(bx + 2, 18, KN[3])

    # Plump navy velvet throw pillow + cream cylindrical bolster against left arm (x=5..13, y=9..18)
    cv.rect(6, 9, 12, 15, NV[3])
    cv.hline(7, 11, 8, NV[0])
    cv.hline(7, 11, 9, NV[5])
    cv.vline(6, 9, 15, NV[1])
    cv.vline(12, 9, 15, NV[1])
    # Cylindrical cream & gold bolster in front of navy pillow
    cv.rect(7, 13, 13, 18, CR[5])
    cv.hline(8, 12, 13, W[6])
    cv.hline(7, 13, 18, CR[2])
    cv.set(10, 15, YL[4])  # Brass button end of bolster

    # Tailored navy-and-gold cashmere throw blanket draped over foot of chaise (x=24..30, y=13..24)
    cv.rect(24, 13, 29, 20, NV[2])
    cv.vline(24, 13, 24, NV[4])
    cv.vline(29, 13, 24, NV[1])
    cv.vline(25, 13, 24, YL[4])  # Gold stripe along throw
    cv.rect(24, 21, 29, 24, NV[1])
    cv.hline(24, 29, 21, NV[4])
    # Fringe tassels at bottom of throw
    for tx in (24, 26, 28):
        cv.set(tx, 24, YL[4])

    # Crisp 1px front seat piping highlight (y=20) + thick upholstered front apron (y=21..24)
    for x in range(4, 34):
        if not (24 <= x <= 29):
            cv.set(x, 20, W[6])
            cv.set(x, 21, CR[4])
            cv.set(x, 22, CR[3])
            cv.set(x, 23, KN[2])
            cv.set(x, 24, KN[1])

    # --- Right: Petite Brass-Rimmed White Marble Drink Side Table (x=37..46, y=8..28) ---
    # Weighted cylindrical marble & brass pedestal base (x=39..44, y=24..28)
    cv.rect(39, 25, 44, 27, CW[4])
    cv.hline(39, 44, 24, YL[4])
    cv.vline(39, 25, 27, W[6])
    cv.vline(44, 25, 27, CW[1])
    cv.hline(39, 44, 28, YL[2])
    # Slender brushed-brass pedestal stem (x=41..42, y=17..24)
    cv.vline(41, 17, 24, YL[5])
    cv.vline(42, 17, 24, YL[2])
    # 5px 3/4 elliptical white marble tabletop with brushed-brass gallery rim (x=37..46, y=12..16)
    cv.ellipse(41.5, 14.2, 4.8, 2.4, YL[3])
    cv.ellipse(41.5, 13.8, 4.2, 1.8, W[6])
    cv.set(40, 14, CW[3])  # Marble vein
    cv.set(43, 14, CW[3])
    cv.hline(38, 45, 16, YL[4])
    # Crystal champagne/whiskey glass on drink table (x=40..43, y=8..13)
    cv.rect(40, 8, 42, 11, GL[5])
    cv.set(40, 8, W[6])
    cv.hline(41, 42, 10, YL[4])  # Golden champagne inside glass
    cv.vline(41, 12, 13, W[6])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c16-ice-vending-alc (2x3 -> 32x48, Class A)
# Brushed-stainless hotel corridor commercial ice dispenser machine with
# recessed chute, drip grate, and small chrome ice bucket
# ---------------------------------------------------------------------------
def draw_ice_vending_alc(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(32, 48, P)
    W = P["white"]
    CW = P["coolwhite"]
    ST = P["steel"]
    KR = P["kuro"]
    NV = P["navy"]
    GL = P["glass"]
    TL = P["teal"]
    GR = P["green"]
    YL = P["yellow"]
    WD = P["wood"]
    DW = P["darkwood"]

    # Ground contact shadow
    cv.rect(3, 45, 30, 46, KR[0])
    cv.vline(30, 29, 45, KR[0])

    # --- Main Brushed-Stainless Commercial Ice Machine Tower (x=2..22, y=2..45) ---
    # Strict vertical outer edges (no trapezoid, no isometric side face)
    cv.rect(2, 2, 22, 45, ST[3])
    cv.vline(2, 2, 45, ST[0])
    cv.vline(22, 2, 45, ST[0])
    cv.hline(2, 22, 2, ST[0])

    # Class A 7px deep 3/4 rectangular stainless top plane (y=2..8)
    cv.rect(3, 3, 21, 7, ST[5])
    cv.hline(3, 21, 3, ST[6])
    # Top condenser exhaust vent grille slats
    cv.rect(6, 4, 18, 6, KR[2])
    cv.hline(7, 17, 5, ST[4])
    # Crisp 1px front brushed-steel bevel (y=8) + 1px dark seam shadow (y=9)
    cv.hline(3, 21, 8, W[6])
    cv.hline(3, 21, 9, ST[0])

    # Upper insulated ice hopper front panel (y=10..21) with brushed metallic sheen
    for x in range(3, 22):
        tone = ST[5] if x in (5, 6, 7, 16) else (ST[4] if x < 15 else ST[3])
        cv.vline(x, 10, 21, tone)
    cv.vline(3, 10, 43, ST[5])
    cv.vline(21, 10, 43, ST[2])

    # Hotel navy-&-brass plaque reading "ICE" (x=5..19, y=12..17)
    cv.border_rect(5, 12, 19, 17, NV[1], YL[3])
    # Crisp 1x pixel letters I-C-E with clear 1px letter spacing (y=13..16)
    cv.vline(7, 13, 16, W[6])                  # I (x=7)
    cv.vline(9, 13, 16, W[6])                  # C (x=9..10)
    cv.set(10, 13, W[6])
    cv.set(10, 16, W[6])
    cv.vline(12, 13, 16, W[6])                 # E (x=12..13)
    cv.set(13, 13, W[6])
    cv.set(13, 14, W[6])
    cv.set(13, 16, W[6])
    # Status LEDs
    cv.set(16, 14, GR[4])
    cv.set(16, 15, TL[4])
    cv.hline(4, 20, 20, ST[1])

    # Recessed dark dispensing chute alcove (x=5..19, y=21..33)
    cv.border_rect(5, 21, 19, 33, KR[1], ST[0])
    cv.hline(6, 18, 22, KR[0])
    # Brushed-steel ice chute funnel at top center (x=10..14, y=22..25)
    cv.rect(10, 22, 14, 25, ST[4])
    cv.vline(11, 22, 25, ST[6])
    cv.hline(10, 14, 25, ST[1])
    # Illuminated cyan sanitary dispense push-pad (x=10..14, y=26..29)
    cv.rect(10, 26, 14, 29, GL[4])
    cv.hline(11, 13, 27, GL[6])
    # Fresh sparkling ice cubes resting on grate (y=30..31)
    cv.set(9, 31, GL[6])
    cv.set(11, 30, W[6])
    cv.set(12, 31, CW[5])
    cv.set(14, 31, GL[5])
    # Slatted stainless drip tray grate (y=32..33)
    cv.hline(6, 18, 32, ST[5])
    for gx in range(7, 18, 2):
        cv.set(gx, 32, KR[1])
    cv.hline(6, 18, 33, ST[3])

    # Lower service compressor access panel with louvered vents (y=34..43)
    cv.rect(4, 34, 20, 43, ST[3])
    cv.vline(5, 34, 43, ST[4])
    for ly in (36, 38, 40, 42):
        cv.hline(7, 17, ly, ST[1])
        cv.hline(7, 17, ly + 1, ST[4])

    # Recessed dark steel toe-kick plinth (y=44..45)
    cv.rect(2, 44, 22, 45, KR[1])
    cv.hline(2, 22, 45, KR[0])

    # --- Attached Right Walnut/Brass Courtesy Bucket Stand + Chrome Ice Bucket (x=22..29, y=19..45) ---
    # Stand cabinet body (x=22..29, y=27..45) with 4px 3/4 top shelf (y=27..30)
    cv.rect(22, 27, 29, 45, DW[2])
    cv.vline(29, 27, 45, DW[0])
    cv.rect(23, 28, 28, 30, WD[4])
    cv.hline(23, 28, 28, WD[5])
    cv.hline(23, 28, 31, YL[4])  # Brass front lip
    cv.hline(23, 28, 32, DW[0])
    # Open lower shelf with folded white bar towel
    cv.rect(24, 35, 27, 42, DW[1])
    cv.rect(24, 39, 27, 41, W[5])
    cv.hline(24, 27, 39, W[6])
    cv.rect(22, 44, 29, 45, KR[1])

    # Gleaming cylindrical chrome hotel ice bucket on top of stand (x=23..28, y=20..28)
    # Brass arched bail handle + ice tongs
    cv.hline(24, 27, 19, YL[4])
    cv.set(23, 20, YL[3])
    cv.set(28, 20, YL[3])
    # 4px elliptical bucket lid / ice rim (y=20..23)
    cv.rect(23, 21, 28, 28, ST[3])
    cv.hline(24, 27, 20, ST[6])
    cv.hline(23, 28, 21, W[6])
    cv.hline(24, 27, 22, GL[5])  # Ice glints inside bucket top
    cv.set(25, 21, W[6])
    # Chrome cylinder body shading
    cv.vline(23, 21, 28, ST[1])
    cv.vline(24, 23, 28, ST[6])
    cv.vline(25, 23, 28, ST[5])
    cv.vline(27, 23, 28, ST[2])
    cv.vline(28, 21, 28, ST[0])
    cv.hline(24, 27, 28, ST[1])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c16-hotel-valet-std (1x2 -> 16x32, Class C)
# Classic mahogany hotel suite suit-valet stand holding a neatly draped
# navy blazer, tie bar, and brass pocket tray
# ---------------------------------------------------------------------------
def draw_hotel_valet_std(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(16, 32, P)
    W = P["white"]
    CW = P["coolwhite"]
    WD = P["wood"]
    DW = P["darkwood"]
    BR = P["brick"]
    YL = P["yellow"]
    NV = P["navy"]
    RD = P["red"]
    KR = P["kuro"]

    # Ground contact shadow under curved sled feet
    cv.rect(3, 28, 13, 30, KR[0])
    cv.hline(4, 12, 30, KR[1])

    # Rear shoe-rest brass rod & back base arch (higher & darker for Class C 3/4 depth)
    cv.hline(4, 11, 26, DW[1])
    cv.hline(5, 10, 27, YL[2])

    # Twin mahogany uprights below jacket (x=5, x=10, y=20..28)
    for ux in (5, 10):
        cv.vline(ux, 20, 28, BR[2])
    cv.vline(6, 20, 27, DW[2])

    # Front curved mahogany base feet + brass toe caps (lower & brighter, y=28..29)
    cv.rect(3, 28, 6, 29, BR[3])
    cv.set(3, 29, YL[4])
    cv.rect(9, 28, 12, 29, BR[2])
    cv.set(12, 29, YL[3])
    cv.hline(5, 10, 28, BR[3])

    # Horizontal mahogany trouser/tie bar + draped crimson-gold silk tie tail (y=21..24)
    cv.hline(3, 12, 21, BR[4])
    cv.set(3, 21, YL[4])
    cv.set(12, 21, YL[3])
    cv.hline(4, 11, 22, DW[1])
    # Folded charcoal dress trousers over left half of bar
    cv.rect(6, 21, 9, 25, KR[3])
    cv.vline(6, 21, 25, KR[4])
    cv.vline(9, 21, 25, KR[1])

    # Top brass finial knob & mahogany coat-yoke crest (y=2..5)
    cv.rect(7, 2, 8, 3, YL[4])
    cv.set(7, 2, YL[5])
    cv.hline(5, 10, 4, BR[3])
    cv.hline(4, 11, 5, BR[4])

    # Brass pocket/watch valet tray just below hanger neck (x=6..9, y=6..7)
    cv.hline(6, 9, 6, YL[5])

    # Tailored deep-navy suit blazer draped neatly on shoulders (x=2..13, y=5..20)
    # 3/4 shoulder top slope
    cv.hline(4, 11, 5, NV[4])
    cv.hline(3, 12, 6, NV[4])
    cv.rect(3, 7, 12, 19, NV[2])
    # Sleeves hanging cleanly at sides (x=2..3 and x=12..13, y=7..18)
    cv.rect(2, 7, 3, 18, NV[3])
    cv.vline(2, 7, 18, NV[4])
    cv.vline(1, 8, 17, NV[0])
    cv.rect(12, 7, 13, 18, NV[1])
    cv.vline(14, 8, 17, NV[0])
    cv.set(2, 18, W[5])   # Crisp shirt cuff hint? No, empty blazer on valet stand: brass sleeve buttons!
    cv.set(2, 17, YL[4])
    cv.set(13, 17, YL[3])

    # V-neck opening showing mahogany neck, brass tray glint & silk striped tie
    cv.rect(6, 6, 9, 10, W[5])     # Crisp white dress shirt on stand or valet tray
    cv.hline(6, 9, 6, YL[4])       # Brass collar/valet tray rim
    cv.vline(7, 7, 12, RD[3])      # Crimson silk tie
    cv.set(7, 8, YL[4])            # Gold tie stripe
    cv.set(7, 10, YL[4])
    cv.vline(8, 7, 11, RD[1])

    # Sculpted notch lapels flanking V-neck
    cv.vline(5, 6, 12, NV[4])
    cv.set(6, 11, NV[4])
    cv.vline(10, 6, 12, NV[3])
    cv.set(9, 11, NV[3])

    # Breast pocket with crisp white pocket square!
    cv.hline(9, 10, 10, W[6])
    cv.hline(9, 10, 11, NV[1])

    # Center blazer seam, two gold blazer buttons & tailored hem cutaway
    cv.vline(7, 13, 19, NV[0])
    cv.set(8, 14, YL[4])
    cv.set(8, 16, YL[4])
    cv.hline(3, 6, 20, NV[0])
    cv.hline(9, 12, 20, NV[0])
    cv.set(7, 19, DW[1])
    cv.set(8, 19, NV[1])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c16-dnd-door-panel (1x2 -> 16x32, Class B)
# Sleek backlit brushed-brass hotel room number plate with illuminated
# 'Do Not Disturb' red indicator and keycard reader
# ---------------------------------------------------------------------------
def draw_dnd_door_panel(P: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = Canvas(16, 32, P)
    W = P["white"]
    CR = P["cream"]
    YL = P["yellow"]
    SW = P["straw"]
    DW = P["darkwood"]
    KR = P["kuro"]
    RD = P["red"]
    OR = P["orange"]
    TL = P["teal"]
    GL = P["glass"]
    SN = P["stone"]

    # Subtle 1px right & bottom wall drop shadow (Class B slim wall-mounted fixture)
    cv.vline(13, 5, 28, SN[1])
    cv.hline(4, 13, 28, SN[1])

    # Warm amber/cream LED backlit halo rim around dark-bronze backplate (x=2..13, y=3..27)
    cv.hline(3, 12, 3, CR[5])
    cv.vline(2, 4, 26, CR[5])
    cv.vline(13, 4, 26, YL[3])
    cv.hline(3, 12, 27, YL[3])

    # Outer dark-bronze architectural housing (x=3..12, y=4..27)
    cv.rect(3, 4, 12, 27, KR[0])

    # Class B slim 2px 3/4 top brushed-brass bezel (y=4..5 — NEVER a bulky 5px block!)
    cv.hline(3, 12, 4, YL[4])
    cv.hline(4, 11, 5, YL[5])

    # Upper brushed-brass room number faceplate (x=4..11, y=6..14)
    for y in range(6, 15):
        for x in range(4, 12):
            # Subtle diagonal metallic brushed-brass sheen
            d = x + y
            if d in (12, 13, 14):
                c = YL[5]
            elif d in (11, 15, 16):
                c = YL[4]
            elif d in (17, 18):
                c = SW[3]
            else:
                c = YL[3]
            cv.set(x, y, c)

    # Crisp dark-bronze engraved room number "52" (y=8..12)
    # Digit '5' at x=4..6, y=8..12
    ink = DW[0]
    cv.hline(4, 6, 8, ink)
    cv.set(4, 9, ink)
    cv.hline(4, 6, 10, ink)
    cv.set(6, 11, ink)
    cv.hline(4, 6, 12, ink)
    # Digit '2' at x=8..10, y=8..12
    cv.hline(8, 10, 8, ink)
    cv.set(10, 9, ink)
    cv.hline(8, 10, 10, ink)
    cv.set(8, 11, ink)
    cv.hline(8, 10, 12, ink)

    # Thin horizontal brass divider groove (y=15)
    cv.hline(4, 11, 15, YL[1])

    # Middle obsidian-glass DND & Doorbell status module (x=4..11, y=16..20)
    cv.rect(4, 16, 11, 20, KR[1])
    # Vivid illuminated red "Do Not Disturb" indicator pill (x=5..8, y=17..19)
    cv.rect(5, 17, 8, 19, RD[3])
    cv.hline(5, 8, 18, RD[4])
    cv.hline(6, 7, 18, OR[5])  # Bright glowing red-amber LED core
    cv.set(5, 17, RD[2])
    cv.set(8, 19, RD[2])
    # Illuminated warm chime touch icon on right (x=10, y=17..19)
    cv.set(10, 17, YL[4])
    cv.set(10, 18, W[6])
    cv.set(10, 19, YL[3])

    # Lower RFID contactless keycard reader pad (x=4..11, y=21..26)
    cv.hline(4, 11, 21, YL[2])
    cv.rect(4, 22, 11, 26, KR[1])
    cv.vline(4, 22, 26, KR[2])
    # Glowing cyan/ice-blue contactless RFID wave symbol (x=6..9, y=23..25)
    cv.set(6, 24, W[6])
    cv.set(7, 23, GL[6])
    cv.set(7, 25, GL[6])
    cv.set(8, 24, GL[5])
    cv.set(9, 23, TL[4])
    cv.set(9, 24, TL[4])
    cv.set(9, 25, TL[4])

    return cv.img


GENERATORS = [
    ("mo2k-c16-suite-king-bed", 4, 3, "A", draw_suite_king_bed),
    ("mo2k-c16-roomservice-cart", 2, 2, "C", draw_roomservice_cart),
    ("mo2k-c16-housekeep-cart", 3, 2, "A", draw_housekeep_cart),
    ("mo2k-c16-minibar-cabinet", 2, 2, "A", draw_minibar_cabinet),
    ("mo2k-c16-luggage-rack-hd", 2, 2, "C", draw_luggage_rack),
    ("mo2k-c16-bathrobe-rack", 2, 3, "A", draw_bathrobe_rack),
    ("mo2k-c16-suite-chaise", 3, 2, "A", draw_suite_chaise),
    ("mo2k-c16-ice-vending-alc", 2, 3, "A", draw_ice_vending_alc),
    ("mo2k-c16-hotel-valet-std", 1, 2, "C", draw_hotel_valet_std),
    ("mo2k-c16-dnd-door-panel", 1, 2, "B", draw_dnd_door_panel),
]


def verify_sprite(
    name: str,
    img: Image.Image,
    expected_w: int,
    expected_h: int,
    allowed_rgb: set[tuple[int, int, int]],
) -> None:
    assert img.size == (expected_w, expected_h), f"{name}: size {img.size} != {(expected_w, expected_h)}"
    px = img.load()
    pv = 0
    av = 0
    black = 0
    opaque = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a > 0:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    black += 1
                if (r, g, b) not in allowed_rgb:
                    pv += 1
    assert pv == 0 and av == 0 and black == 0 and opaque > 0, (
        f"{name}: pv={pv}, av={av}, black={black}, opaque={opaque}"
    )


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 290
    cell_h = 250
    pad = 20
    header_h = 48
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c16_b02 (Hotel Suite | Guestroom | Room Service) - 4x QA Sheet (fable-city)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, tw, th, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(44, 46, 62, 255),
            outline=(78, 82, 104, 255),
        )

        up_w = img.width * scale
        up_h = img.height * scale
        gx0 = cx0 + (cell_w - up_w) // 2
        gy0 = cy0 + 22 + (176 - up_h) // 2

        # Checkerboard + 16px tile grid backdrop inside sprite bounding box
        for ty in range(th):
            for tx in range(tw):
                bx0 = gx0 + tx * 16 * scale
                by0 = gy0 + ty * 16 * scale
                bg = (58, 61, 78, 255) if (tx + ty) % 2 == 0 else (50, 53, 69, 255)
                draw.rectangle([bx0, by0, bx0 + 16 * scale - 1, by0 + 16 * scale - 1], fill=bg)
        draw.rectangle([gx0 - 1, gy0 - 1, gx0 + up_w, gy0 + up_h], outline=(104, 110, 134, 255))

        up = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (gx0, gy0))

        short_id = item_id.replace("mo2k-c16-", "")
        draw.text(
            (cx0 + 12, cy0 + cell_h - 42),
            f"{short_id}",
            fill=(250, 243, 220, 255),
            font=font,
        )
        draw.text(
            (cx0 + 12, cy0 + cell_h - 26),
            f"{tw}x{th} ({img.width}x{img.height}px) | Class {fcls}",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    pal = load_palette()
    allowed_rgb = {(r, g, b) for ramp in pal.values() for (r, g, b, _) in ramp}
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = {it["id"]: it for it in catalog["batches"]["c16_b02"]["items"]}
    assert len(cat_items) == len(GENERATORS) == 10

    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, tw, th, fcls, fn in GENERATORS:
        meta = cat_items[item_id]
        assert meta["w"] == tw and meta["h"] == th and meta["formClass"] == fcls
        img = fn(pal)
        verify_sprite(item_id, img, tw * 16, th * 16, allowed_rgb)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        rendered.append((item_id, tw, th, fcls, img))

    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites -> {PIECES_DIR}")
    print(f"Generated 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
