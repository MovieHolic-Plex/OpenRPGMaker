#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c13_b03 (소화전·배전함·맨홀·공중전화·우체통 10종)
Blank-slate 1-Pass object-gen-v2 pixel-art generator locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

PAL: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px_access = self.img.load()

    def px(self, x: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = (0, 0, 0, 0) if color is None else color

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def frame(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, color)


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


# ---------------------------------------------------------------------------
# 1. mo2k-c13-fire-hydrant-red (1x2 = 16x32, Form-Class C)
#    인도 빨간 지상식 소화전
# ---------------------------------------------------------------------------
def gen_fire_hydrant_red() -> Image.Image:
    cv = Canvas(1, 2)

    # Sidewalk yellow fire-zone curb block & right-bottom ground contact shadow
    cv.rect(3, 29, 14, 30, c("asphalt", 0))
    cv.px(14, 28, c("asphalt", 0))
    cv.rect(2, 28, 13, 29, c("pavement", 2))
    cv.hline(2, 12, 28, c("pavement", 4))
    # Yellow curb fire-hydrant warning stripe at front edge
    cv.hline(3, 8, 29, c("yellow", 3))
    cv.hline(4, 7, 29, c("yellow", 4))
    cv.hline(9, 11, 29, c("asphalt", 1))

    # Octagonal cast-iron base flange (3/4 rounded collar)
    cv.rect(4, 25, 11, 27, c("maple", 1))
    cv.rect(3, 26, 12, 27, c("maple", 0))
    cv.hline(4, 10, 25, c("red", 2))
    cv.hline(5, 8, 25, c("red", 3))
    cv.hline(4, 11, 26, c("red", 1))
    # Base flange bolts
    for bx in (4, 6, 9, 11):
        cv.px(bx, 26, c("steel", 5))

    # Cylindrical cast-iron main barrel (x=4..11, y=11..25)
    for y in range(11, 25):
        cv.px(4, y, c("maple", 0))
        cv.px(5, y, c("red", 3))
        cv.px(6, y, c("red", 4))
        cv.px(7, y, c("red", 3))
        cv.px(8, y, c("red", 2))
        cv.px(9, y, c("red", 1))
        cv.px(10, y, c("maple", 1))
        cv.px(11, y, c("maple", 0))

    # Vertical fluted ribs on lower barrel
    for y in range(20, 25):
        cv.px(6, y, c("red", 4))
        cv.px(8, y, c("red", 3))
        cv.px(10, y, c("red", 1))

    # Side 2.5-inch hose nozzles + gleaming brass caps (x=1..3 & x=12..14, y=13..17)
    # Left nozzle
    cv.rect(2, 13, 4, 17, c("maple", 0))
    cv.rect(2, 14, 4, 16, c("red", 2))
    cv.hline(2, 4, 14, c("red", 4))
    cv.vline(1, 13, 17, c("yellow", 1))
    cv.vline(1, 14, 16, c("yellow", 4))
    cv.px(1, 14, c("yellow", 5))
    cv.px(0, 15, c("yellow", 3))

    # Right nozzle
    cv.rect(11, 13, 13, 17, c("maple", 0))
    cv.rect(11, 14, 13, 16, c("red", 1))
    cv.hline(11, 13, 14, c("red", 3))
    cv.vline(14, 13, 17, c("yellow", 1))
    cv.vline(14, 14, 16, c("yellow", 3))
    cv.px(14, 14, c("yellow", 4))
    cv.px(15, 15, c("yellow", 2))

    # Center front 4.5-inch steamer pumper nozzle cap (3/4 protruding boss)
    cv.rect(5, 14, 10, 19, c("maple", 0))
    cv.rect(6, 14, 9, 19, c("yellow", 2))
    cv.rect(5, 15, 10, 18, c("yellow", 3))
    cv.rect(6, 15, 8, 17, c("yellow", 4))
    cv.px(6, 15, c("yellow", 5))
    cv.px(7, 16, c("yellow", 5))
    cv.px(8, 17, c("yellow", 2))

    # Draped steel cap-retaining chain below steamer nozzle
    for cx, cy in ((2, 18), (3, 19), (4, 20), (5, 21), (10, 21), (11, 20), (12, 19), (13, 18)):
        cv.px(cx, cy, c("steel", 4))
    for cx, cy in ((6, 21), (7, 22), (8, 22), (9, 21)):
        cv.px(cx, cy, c("steel", 5))

    # Upper bonnet collar flange (3/4 elliptical ring at y=9..12, >=4px dome cap above)
    cv.rect(3, 9, 12, 11, c("maple", 0))
    cv.hline(4, 11, 9, c("red", 3))
    cv.hline(3, 12, 10, c("red", 4))
    cv.hline(9, 11, 10, c("red", 2))
    cv.hline(4, 11, 11, c("maple", 1))
    for bx in (4, 7, 10):
        cv.px(bx, 10, c("red", 5))

    # 3/4 Domed upper bonnet cap (y=5..9 -> 5px curved top cap)
    cv.rect(5, 5, 10, 8, c("red", 2))
    cv.rect(4, 6, 11, 8, c("red", 2))
    cv.hline(5, 9, 5, c("maple", 0))
    cv.px(10, 5, c("maple", 0))
    cv.px(4, 6, c("maple", 0))
    cv.px(11, 6, c("maple", 0))
    cv.px(4, 7, c("maple", 0))
    cv.px(11, 7, c("maple", 0))
    # Sunlit top-left dome plane
    cv.rect(5, 6, 8, 8, c("red", 4))
    cv.rect(6, 6, 7, 7, c("red", 5))
    cv.px(9, 7, c("red", 3))
    cv.px(10, 7, c("red", 1))
    cv.px(10, 8, c("maple", 1))

    # Brass pentagon operating nut on very top (y=3..5)
    cv.rect(6, 3, 9, 5, c("yellow", 1))
    cv.rect(7, 3, 8, 5, c("yellow", 4))
    cv.px(7, 3, c("yellow", 5))
    cv.px(6, 4, c("yellow", 3))
    cv.px(9, 4, c("yellow", 2))

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c13-transformer-box (2x2 = 32x32, Form-Class A)
#    인도 한전 지상 개폐기·배전함
# ---------------------------------------------------------------------------
def gen_transformer_box() -> Image.Image:
    cv = Canvas(2, 2)

    # Bottom-right contact shadow
    cv.rect(4, 29, 30, 30, c("asphalt", 0))
    cv.rect(28, 26, 30, 29, c("asphalt", 0))
    cv.px(29, 25, c("asphalt", 0))

    # Concrete mounting pad plinth (x=2..28, y=25..29)
    cv.rect(2, 25, 28, 29, c("concrete", 0))
    cv.rect(3, 25, 27, 26, c("concrete", 5))
    cv.hline(3, 27, 26, c("concrete", 6))
    cv.rect(3, 27, 27, 28, c("concrete", 3))
    cv.hline(16, 27, 28, c("concrete", 2))
    # Pad expansion joint & anchor plates
    cv.vline(15, 27, 28, c("concrete", 1))
    cv.rect(5, 27, 7, 28, c("steel", 2))
    cv.rect(23, 27, 25, 28, c("steel", 2))

    # Main KEPCO sage-green switchgear cabinet (x=3..27, y=3..25)
    cv.rect(3, 3, 27, 25, c("midori", 0))

    # Class-A 3/4 Top Plane (y=4..10, 7px deep parallel rectangle!)
    cv.rect(4, 4, 26, 9, c("midori", 5))
    cv.hline(4, 25, 4, c("midori", 6))
    cv.vline(4, 4, 9, c("midori", 6))
    cv.hline(4, 26, 9, c("midori", 4))
    # Subtle welded center seam & 4 lifting lug bosses on roof
    cv.vline(15, 4, 9, c("midori", 4))
    cv.vline(16, 4, 9, c("midori", 6))
    for lx, ly in ((5, 5), (24, 5), (5, 8), (24, 8)):
        cv.rect(lx, ly, lx + 1, ly, c("steel", 4))
        cv.px(lx, ly, c("steel", 6))

    # Crisp 1px front roof overhang lip (y=10) + 1px eave shadow (y=11)
    cv.hline(3, 27, 10, c("midori", 6))
    cv.px(3, 10, c("midori", 1))
    cv.px(27, 10, c("midori", 2))
    cv.hline(4, 26, 11, c("midori", 1))

    # Front vertical cabinet body (y=12..24)
    cv.rect(4, 12, 26, 24, c("midori", 3))
    cv.vline(4, 12, 24, c("midori", 4))
    cv.vline(26, 12, 24, c("midori", 2))
    cv.hline(4, 26, 24, c("midori", 1))

    # Twin recessed doors (left x=6..14, right x=16..24, center mullion x=15)
    cv.vline(15, 12, 24, c("midori", 0))
    for dx0, dx1 in ((6, 14), (16, 24)):
        cv.frame(dx0, 13, dx1, 23, c("midori", 1))
        cv.hline(dx0 + 1, dx1, 23, c("midori", 4))
        cv.vline(dx1, 14, 23, c("midori", 4))

    # Left door: KEPCO white/red ID nameplate + yellow high-voltage lightning triangle
    cv.rect(8, 14, 12, 15, c("white", 6))
    cv.px(8, 14, c("red", 3))
    cv.px(8, 15, c("red", 3))
    cv.px(10, 14, c("navy", 2))
    cv.px(11, 14, c("navy", 2))

    # Yellow warning plaque (x=8..12, y=17..21) with lightning bolt
    cv.rect(8, 17, 12, 21, c("yellow", 1))
    cv.rect(8, 17, 12, 20, c("yellow", 4))
    cv.hline(9, 11, 17, c("yellow", 5))
    # Crisp dark/red lightning glyph inside yellow plaque
    cv.px(10, 17, c("red", 2))
    cv.px(9, 18, c("kuro", 0))
    cv.px(10, 18, c("red", 3))
    cv.px(11, 19, c("kuro", 0))
    cv.px(10, 19, c("red", 3))
    cv.px(10, 20, c("kuro", 0))

    # Center stainless T-handles with padlock clasps
    cv.vline(13, 17, 20, c("steel", 5))
    cv.px(13, 20, c("yellow", 4))  # brass padlock
    cv.vline(17, 17, 20, c("steel", 5))

    # Right door: top green/white municipal decal + cooling louver vents
    cv.rect(19, 14, 22, 15, c("teal", 5))
    cv.hline(19, 22, 15, c("blue", 3))
    for vy in (17, 19, 21):
        cv.hline(19, 23, vy, c("midori", 0))
        cv.hline(19, 23, vy + 1, c("midori", 4))

    # Side door hinges
    for hy in (14, 21):
        cv.px(5, hy, c("steel", 3))
        cv.px(25, hy, c("steel", 2))

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c13-phone-booth-mod (2x3 = 32x48, Form-Class A)
#    거리 멀티 공중전화·WiFi 부스
# ---------------------------------------------------------------------------
def gen_phone_booth_mod() -> Image.Image:
    cv = Canvas(2, 3)

    # Bottom-right contact shadow
    cv.rect(5, 45, 29, 46, c("asphalt", 0))
    cv.rect(27, 41, 29, 45, c("asphalt", 0))

    # Stainless & granite base floor slab (x=3..27, y=42..45)
    cv.rect(3, 42, 27, 45, c("steel", 0))
    cv.hline(4, 26, 42, c("steel", 5))
    cv.rect(4, 43, 26, 44, c("steel", 3))
    cv.hline(15, 26, 44, c("steel", 2))

    # Main booth outer silhouette (x=4..26, y=3..42)
    cv.rect(4, 3, 26, 42, c("navy", 0))

    # Class-A 3/4 Canopy Roof Top Plane (y=3..9 -> 7px flat metallic/blue roof!)
    cv.rect(3, 3, 27, 9, c("navy", 1))
    cv.rect(4, 4, 26, 8, c("blue", 4))
    cv.hline(4, 25, 4, c("blue", 5))
    cv.vline(4, 4, 8, c("blue", 5))
    # Brushed aluminum center roof panel + WiFi dome antenna on roof
    cv.rect(7, 5, 23, 7, c("steel", 4))
    cv.hline(7, 22, 5, c("steel", 6))
    for rx in (10, 15, 20):
        cv.vline(rx, 5, 7, c("steel", 3))
    # Small white smart-WiFi puck antenna seated cleanly on roof deck
    cv.rect(20, 4, 24, 6, c("steel", 2))
    cv.rect(21, 3, 23, 5, c("coolwhite", 5))
    cv.px(21, 3, c("white", 6))
    cv.px(22, 4, c("teal", 4))

    # 1px crisp front roof edge (y=9)
    cv.hline(3, 27, 9, c("coolwhite", 5))

    # Glowing Header Sign Fascia (y=10..14) + 1px eave shadow (y=15)
    cv.rect(4, 10, 26, 14, c("blue", 2))
    cv.rect(5, 11, 25, 13, c("blue", 3))
    # Left glowing cyan WiFi badge
    cv.rect(6, 11, 10, 13, c("teal", 4))
    cv.px(8, 13, c("white", 6))
    cv.hline(7, 9, 11, c("white", 6))
    # Center glowing white PHONE banner
    cv.rect(12, 11, 19, 13, c("coolwhite", 5))
    cv.hline(13, 18, 12, c("blue", 2))
    cv.px(14, 12, c("coolwhite", 5))
    cv.px(17, 12, c("coolwhite", 5))
    # Right red SOS emergency badge
    cv.rect(21, 11, 24, 13, c("red", 3))
    cv.hline(22, 23, 12, c("white", 6))
    # Eave shadow
    cv.hline(4, 26, 15, c("navy", 0))

    # Booth Structural Posts & Glass Enclosure (y=16..41)
    # Brushed steel + blue outer corner pillars
    for px0 in (4, 25):
        cv.vline(px0, 16, 41, c("navy", 0))
    cv.vline(5, 16, 41, c("steel", 5))
    cv.vline(6, 16, 41, c("blue", 3))
    cv.vline(24, 16, 41, c("blue", 2))
    cv.vline(25, 16, 41, c("steel", 3))

    # Interior visible behind clear tempered glass (x=7..23, y=16..36)
    cv.rect(7, 16, 23, 36, c("glass", 2))
    # Warm-cool ceiling LED diffuser glow at top of interior
    cv.hline(7, 23, 16, c("coolwhite", 5))
    cv.hline(8, 22, 17, c("glass", 5))
    # Back stainless interior panel (x=8..18, y=18..35)
    cv.rect(8, 18, 18, 35, c("steel", 2))
    cv.rect(9, 18, 17, 31, c("steel", 3))

    # Silver KT-style Multimedia Payphone mounted inside (x=9..16, y=20..30)
    cv.rect(9, 20, 16, 30, c("steel", 1))
    cv.rect(10, 21, 15, 29, c("steel", 5))
    cv.hline(10, 15, 21, c("steel", 6))
    # Glowing cyan payphone LCD screen
    cv.rect(12, 22, 15, 24, c("teal", 4))
    cv.px(12, 22, c("teal", 5))
    cv.px(13, 22, c("white", 6))
    # Metallic keypad grid & green card slot
    cv.rect(12, 26, 14, 28, c("steel", 3))
    cv.px(12, 26, c("white", 5))
    cv.px(14, 26, c("white", 5))
    cv.px(12, 28, c("white", 5))
    cv.px(14, 28, c("white", 5))
    cv.px(15, 26, c("green", 4))
    # Dark handset on left cradle + armored cord
    cv.vline(10, 22, 27, c("kuro", 1))
    cv.px(10, 22, c("kuro", 2))
    cv.px(10, 27, c("kuro", 2))
    cv.px(11, 29, c("steel", 2))
    cv.px(10, 30, c("steel", 2))

    # Interior stainless writing shelf (y=31..32)
    cv.hline(8, 18, 31, c("steel", 5))
    cv.hline(8, 18, 32, c("steel", 1))

    # Right glass door panel & diagonal glass specular reflection (x=19..23)
    cv.vline(18, 16, 41, c("steel", 4))  # door frame mullion
    cv.rect(19, 18, 23, 36, c("glass", 3))
    for step in range(5):
        cv.px(19 + step, 21 + step, c("glass", 6))
        cv.px(19 + step, 22 + step, c("glass", 5))
    for step in range(4):
        cv.px(20 + step, 29 + step, c("glass", 5))
    # Vertical stainless door pull handle
    cv.vline(19, 27, 31, c("white", 6))

    # Lower blue & stainless kickplate + emergency AED compartment (y=37..41)
    cv.hline(6, 24, 36, c("steel", 4))
    cv.rect(7, 37, 17, 41, c("blue", 2))
    cv.rect(8, 38, 12, 40, c("red", 3))  # AED box window
    cv.px(10, 39, c("white", 6))
    cv.rect(19, 37, 23, 41, c("blue", 3))

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c13-phone-booth-red (2x3 = 32x48, Form-Class A)
#    클래식 레드 빈티지 전화박스
# ---------------------------------------------------------------------------
def gen_phone_booth_red() -> Image.Image:
    cv = Canvas(2, 3)

    # Ground contact shadow
    cv.rect(5, 45, 29, 46, c("asphalt", 0))
    cv.rect(27, 41, 29, 45, c("asphalt", 0))

    # Cast-iron dark plinth base (x=3..27, y=42..45)
    cv.rect(3, 42, 27, 45, c("kuro", 0))
    cv.hline(4, 26, 42, c("kuro", 3))
    cv.rect(4, 43, 26, 44, c("kuro", 1))
    cv.hline(4, 15, 43, c("kuro", 2))

    # Main crimson body contour (x=4..26, y=4..42)
    cv.rect(4, 5, 26, 42, c("maple", 0))

    # Class-A 3/4 Shallow-Domed K6 Crown Roof (y=2..10 -> 8px deep 3/4 domed roof!)
    cv.rect(6, 2, 24, 4, c("maple", 0))
    cv.rect(4, 4, 26, 10, c("maple", 0))
    cv.rect(7, 3, 23, 4, c("red", 4))
    cv.hline(8, 19, 3, c("red", 5))
    cv.rect(5, 4, 25, 9, c("red", 3))
    # Sunlit top-left dome quadrant + sculpted ribs
    cv.rect(5, 4, 21, 7, c("red", 4))
    cv.rect(6, 4, 16, 6, c("red", 5))
    cv.hline(5, 25, 9, c("red", 2))
    cv.vline(25, 5, 9, c("red", 1))
    # Corner domed bosses
    for bx in (5, 24):
        cv.px(bx, 8, c("red", 4))

    # Crisp 1px cornice molding (y=10)
    cv.hline(3, 27, 10, c("red", 4))
    cv.hline(4, 18, 10, c("red", 5))
    cv.px(3, 10, c("maple", 0))
    cv.px(27, 10, c("maple", 0))

    # Pediment header with gold crown & backlit TELEPHONE transom plaque (y=11..14)
    cv.rect(4, 11, 26, 14, c("red", 2))
    # Tiny gold crown emblem above transom
    cv.hline(14, 16, 11, c("yellow", 4))
    cv.px(15, 10, c("yellow", 5))
    # Dark navy/black TELEPHONE plaque with crisp cream letters
    cv.rect(7, 12, 23, 14, c("kuro", 0))
    cv.rect(8, 12, 22, 13, c("navy", 1))
    for tx in (9, 11, 13, 15, 17, 19, 21):
        cv.px(tx, 12, c("cream", 6))
        cv.px(tx, 13, c("cream", 4))
    # Under-cornice 1px shadow (y=15)
    cv.hline(4, 26, 15, c("maple", 0))

    # Thick Crimson Corner Pilasters (x=4..6 and x=24..26, y=16..41)
    cv.rect(5, 16, 6, 41, c("red", 3))
    cv.vline(5, 16, 41, c("red", 4))
    cv.rect(24, 16, 25, 41, c("red", 2))
    cv.vline(25, 16, 41, c("red", 1))

    # Recessed Door Frame (x=7..23, y=16..41)
    cv.frame(7, 16, 23, 41, c("maple", 1))
    cv.rect(8, 17, 22, 35, c("red", 3))

    # Warm Golden Interior Glow inside 3-column x 4-row Muntin Glass Grid (x=9..21, y=18..34)
    cv.rect(9, 18, 21, 34, c("cream", 5))
    cv.rect(9, 18, 21, 21, c("yellow", 5))   # warm ceiling bulb glow
    cv.rect(9, 22, 21, 28, c("yellow", 4))
    cv.rect(9, 29, 21, 34, c("orange", 4))

    # Silhouette of vintage black rotary telephone & brass receiver inside (behind glass!)
    cv.rect(11, 23, 15, 29, c("kuro", 1))
    cv.px(13, 25, c("yellow", 4))  # rotary dial
    cv.px(13, 26, c("cream", 5))
    cv.vline(10, 24, 28, c("kuro", 2))  # receiver

    # Crisp crimson glass muntin grid bars (vertical x=13, 17; horizontal y=22, 26, 30)
    for gx in (13, 17):
        cv.vline(gx, 18, 34, c("red", 2))
    for gy in (22, 26, 30):
        cv.hline(9, 21, gy, c("red", 2))
    cv.frame(8, 17, 22, 35, c("red", 2))

    # Brass door pull handle on right stile
    cv.vline(22, 27, 30, c("yellow", 4))
    cv.px(22, 27, c("yellow", 5))

    # Solid crimson lower kick-panel with classic molded inset rectangle (y=36..41)
    cv.rect(8, 36, 22, 41, c("red", 2))
    cv.frame(9, 37, 21, 40, c("maple", 1))
    cv.hline(10, 20, 40, c("red", 3))
    cv.rect(10, 38, 20, 39, c("red", 2))

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c13-manhole-steam (2x1 = 32x16, Form-Class C)
#    도로 주철 맨홀뚜껑 & 김 모락모락
# ---------------------------------------------------------------------------
def gen_manhole_steam() -> Image.Image:
    cv = Canvas(2, 1)

    # 3/4 foreshortened circular cast-iron collar & manhole disc (cx=15.5, cy=10.0, rx=12.5, ry=5.2)
    cv.ellipse(16.0, 10.4, 12.6, 5.1, c("asphalt", 0))   # subtle ground seat shadow
    cv.ellipse(15.5, 10.0, 12.5, 5.0, c("ibushi", 0))    # outer iron collar contour
    cv.ellipse(15.5, 10.0, 11.6, 4.4, c("ibushi", 3))    # outer iron collar rim
    # Sunlit south-right collar highlight & sunken north inner bevel
    for x in range(6, 25):
        cv.px(x, 6, c("ibushi", 1))
    cv.ellipse(15.5, 10.2, 10.2, 3.8, c("ibushi", 2))    # inner cast-iron lid plate

    # Concentric ring + weathered iron patina & waffle grip lugs
    cv.ellipse(15.5, 10.2, 7.6, 2.7, c("ibushi", 1))
    cv.ellipse(15.5, 10.2, 6.8, 2.3, c("ibushi", 3))
    for lx in range(7, 25, 2):
        for ly in (8, 10, 12):
            dx = (lx - 15.5) / 9.5
            dy = (ly - 10.2) / 3.4
            if dx * dx + dy * dy <= 0.9:
                cv.px(lx, ly, c("ibushi", 4) if (lx + ly) % 4 == 0 else c("cha", 2))

    # Center municipal badge & pry-notch + 2 dark vent holes
    cv.rect(14, 9, 17, 11, c("ibushi", 4))
    cv.hline(15, 16, 10, c("ibushi", 5))
    cv.px(6, 10, c("kuro", 0))   # pry slot left
    cv.px(25, 10, c("kuro", 0))  # pry slot right
    # Dark steam vent openings
    cv.rect(10, 9, 11, 10, c("kuro", 0))
    cv.rect(20, 9, 21, 10, c("kuro", 0))
    cv.px(15, 8, c("kuro", 0))

    # Rim highlight along front-bottom arc
    for x in range(9, 23):
        cv.px(x, 14, c("ibushi", 4))
    for x in range(12, 20):
        cv.px(x, 14, c("ibushi", 5))

    # Crisp pixel-art wisps of pale subterranean steam drifting organically (y=0..8, binary alpha 255!)
    # Left short wisp curling gently right from (10, 8)
    left_wisp = [
        (10, 8, c("ibushi", 4)),
        (10, 7, c("coolwhite", 2)), (9, 6, c("coolwhite", 3)),
        (10, 6, c("coolwhite", 4)), (10, 5, c("coolwhite", 5)),
        (11, 4, c("coolwhite", 3)), (11, 3, c("coolwhite", 2)),
    ]
    # Center main wisp curling from (15, 7) up to y=0
    mid_wisp = [
        (15, 7, c("coolwhite", 2)),
        (15, 6, c("coolwhite", 4)), (16, 6, c("coolwhite", 2)),
        (14, 5, c("coolwhite", 3)), (15, 5, c("coolwhite", 5)),
        (15, 4, c("white", 6)),     (16, 4, c("coolwhite", 3)),
        (16, 3, c("coolwhite", 5)), (17, 2, c("coolwhite", 4)),
        (16, 1, c("coolwhite", 3)), (17, 0, c("coolwhite", 2)),
    ]
    # Right soft wisp curling from (20, 8)
    right_wisp = [
        (20, 8, c("ibushi", 4)),
        (21, 7, c("coolwhite", 3)), (21, 6, c("coolwhite", 4)),
        (22, 5, c("coolwhite", 3)), (21, 4, c("coolwhite", 2)),
    ]
    for wx, wy, col in left_wisp + mid_wisp + right_wisp:
        cv.px(wx, wy, col)

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c13-street-newsstand (3x3 = 48x48, Form-Class A)
#    거리 가로판매대·신문가판대 부스
# ---------------------------------------------------------------------------
def gen_street_newsstand() -> Image.Image:
    cv = Canvas(3, 3)

    # Bottom-right contact shadow
    cv.rect(5, 45, 45, 46, c("asphalt", 0))
    cv.rect(42, 39, 46, 45, c("asphalt", 0))

    # Base steel skirt & sidewalk threshold (x=3..41, y=43..45)
    cv.rect(3, 43, 41, 45, c("kuro", 0))
    cv.hline(4, 40, 43, c("steel", 3))
    cv.hline(4, 40, 44, c("steel", 1))

    # Main Seoul dark-green kiosk outer body (x=3..41, y=3..43)
    cv.rect(3, 3, 41, 43, c("midori", 0))

    # Class-A 3/4 Flat Roof Deck + Parapet (y=2..10 -> 9px deep 3/4 roof!)
    cv.rect(2, 2, 42, 10, c("midori", 0))
    cv.rect(3, 3, 41, 9, c("midori", 4))
    cv.hline(3, 40, 3, c("midori", 6))
    cv.vline(3, 3, 9, c("midori", 6))
    # Recessed standing-seam metal roof deck
    cv.rect(5, 4, 39, 8, c("midori", 3))
    for rx in range(8, 39, 5):
        cv.vline(rx, 4, 8, c("midori", 2))
        cv.vline(rx + 1, 4, 8, c("midori", 5))
    # Small rooftop exhaust/AC unit on top-left of roof (x=6..14, y=2..6)
    cv.rect(6, 2, 14, 6, c("steel", 1))
    cv.rect(7, 2, 13, 4, c("coolwhite", 5))
    cv.rect(7, 5, 13, 6, c("coolwhite", 3))
    cv.px(9, 5, c("steel", 1))
    cv.px(11, 5, c("steel", 1))

    # Crisp 1px front roof overhang edge (y=10)
    cv.hline(2, 42, 10, c("midori", 6))

    # Seoul Kiosk Header Signboard Fascia (y=11..16)
    cv.rect(3, 11, 41, 16, c("green", 1))
    cv.frame(5, 12, 39, 15, c("midori", 5))
    cv.rect(6, 12, 38, 15, c("green", 0))
    # Left T-money / Bus-Card blue emblem badge
    cv.rect(7, 12, 11, 15, c("blue", 4))
    cv.hline(8, 10, 13, c("white", 6))
    cv.px(9, 14, c("white", 6))
    # Varied crisp Korean signboard glyphs ("가 로 판 매")
    # '가' (x=13..16)
    cv.hline(13, 14, 13, c("white", 6))
    cv.px(14, 14, c("cream", 5))
    cv.vline(16, 13, 14, c("white", 6))
    # '로' (x=18..20)
    cv.hline(18, 20, 13, c("white", 6))
    cv.hline(18, 20, 14, c("cream", 5))
    cv.px(19, 13, c("green", 0))
    # '판' (x=22..25)
    cv.hline(22, 23, 13, c("white", 6))
    cv.hline(22, 24, 14, c("cream", 5))
    cv.vline(25, 13, 14, c("white", 6))
    # '매' (x=27..30)
    cv.vline(27, 13, 14, c("white", 6))
    cv.px(28, 14, c("cream", 5))
    cv.vline(30, 13, 14, c("white", 6))
    cv.px(29, 13, c("white", 6))
    # Right yellow lottery/drink badge
    cv.rect(33, 12, 37, 15, c("yellow", 4))
    cv.rect(34, 13, 36, 14, c("red", 3))

    # Striped Green-and-Cream Retractable Awning Valance (y=17..19) + 1px shadow (y=20)
    for ax in range(2, 43):
        stripe = ((ax - 2) // 3) % 2 == 0
        cv.px(ax, 17, c("green", 3) if stripe else c("cream", 5))
        cv.px(ax, 18, c("green", 2) if stripe else c("cream", 4))
        cv.px(ax, 19, c("green", 0) if stripe else c("cream", 2))
    cv.hline(4, 40, 20, c("kuro", 0))

    # Left & Right Dark-Green Booth Pillars (y=20..42)
    cv.rect(4, 21, 6, 42, c("midori", 3))
    cv.vline(4, 21, 42, c("midori", 4))
    cv.rect(38, 21, 40, 42, c("midori", 2))

    # Warmly Illuminated Kiosk Showcase Window (x=7..37, y=21..30)
    cv.rect(7, 21, 37, 30, c("wood", 1))
    cv.hline(7, 37, 21, c("yellow", 5))  # bright fluorescent tube under awning

    # Left interior: Mini glass beverage cooler packed with colorful drink cans (x=8..16, y=22..30)
    cv.rect(8, 22, 16, 30, c("coolwhite", 4))
    cv.rect(9, 23, 15, 29, c("glass", 1))
    can_cols = [c("red", 3), c("blue", 4), c("green", 4), c("yellow", 4), c("orange", 4), c("teal", 4)]
    for idx, cx in enumerate(range(9, 15)):
        cv.vline(cx, 24, 25, can_cols[idx % len(can_cols)])
        cv.vline(cx, 27, 28, can_cols[(idx + 2) % len(can_cols)])
    cv.hline(9, 15, 26, c("coolwhite", 4))

    # Center interior: Vendor opening, transit-card reader & cash register (x=17..28, y=22..30)
    cv.rect(17, 22, 28, 30, c("wood", 2))
    cv.hline(17, 28, 25, c("wood", 4))
    # Small shelves of gum/cigarettes behind counter
    for sx in range(18, 28, 2):
        cv.px(sx, 23, c("white", 5))
        cv.px(sx + 1, 23, c("red", 3))
        cv.px(sx, 24, c("blue", 4))
    # Transit card recharge pad & small register on counter
    cv.rect(18, 27, 21, 29, c("coolwhite", 4))
    cv.px(19, 28, c("teal", 5))
    cv.rect(24, 28, 27, 29, c("blue", 4))

    # Right showcase rack: Hanging colorful snack bags & candy boxes (x=29..37, y=22..30)
    cv.rect(29, 22, 37, 30, c("wood", 1))
    snack_palette = [
        (c("yellow", 4), c("yellow", 3)),
        (c("red", 4), c("red", 2)),
        (c("teal", 4), c("teal", 3)),
        (c("orange", 4), c("orange", 3)),
    ]
    for r_i, sy in enumerate((23, 27)):
        for c_i, sx in enumerate((30, 32, 34, 36)):
            hi, lo = snack_palette[(r_i + c_i) % 4]
            cv.px(sx, sy, hi)
            cv.px(sx, sy + 1, lo)

    # 3/4 Projecting Front Counter Ledge & Newspaper Display Rack (x=3..39, y=31..35)
    cv.rect(3, 31, 39, 34, c("steel", 5))
    cv.hline(3, 39, 31, c("white", 6))
    cv.hline(3, 39, 34, c("steel", 2))
    # Neat stacks of folded morning newspapers & colorful magazines on counter top!
    # Newspaper stack 1 (x=5..11, y=30..33)
    cv.rect(5, 30, 11, 33, c("white", 6))
    cv.hline(6, 10, 30, c("blue", 3))
    cv.hline(6, 10, 32, c("kuro", 3))
    # Newspaper stack 2 (x=13..19, y=30..33)
    cv.rect(13, 30, 19, 33, c("coolwhite", 5))
    cv.hline(14, 18, 30, c("red", 3))
    cv.hline(14, 18, 32, c("kuro", 3))
    # Magazine stacks (x=28..37, y=30..33)
    cv.rect(28, 30, 32, 33, c("yellow", 4))
    cv.rect(29, 31, 31, 32, c("red", 3))
    cv.rect(33, 30, 37, 33, c("teal", 4))
    cv.rect(34, 31, 36, 32, c("white", 6))

    # Lower Fluted Dark-Green Kiosk Skirt + angled magazine pocket rack (y=35..42)
    cv.rect(4, 35, 38, 42, c("midori", 2))
    cv.hline(4, 38, 35, c("midori", 0))
    # Angled front magazine/newspaper rack on left skirt (x=6..21, y=36..41)
    cv.rect(6, 36, 21, 41, c("midori", 1))
    for mx, mcol in ((7, c("white", 5)), (11, c("cream", 5)), (15, c("pink", 4)), (18, c("blue", 5))):
        cv.rect(mx, 37, mx + 2, 40, mcol)
        cv.hline(mx, mx + 2, 37, c("red", 3) if mx % 2 else c("blue", 3))
    cv.hline(6, 21, 39, c("steel", 4))  # chrome retainer bar
    # Fluted vertical ribs on right skirt (x=23..37)
    for fx in range(24, 38, 2):
        cv.vline(fx, 36, 42, c("midori", 1))
        cv.vline(fx + 1, 36, 42, c("midori", 3))

    # Iconic Sidewalk Umbrella Stand on the right side (x=39..45, y=28..44)
    # Colorful rolled umbrellas poking upward at angles
    cv.vline(40, 28, 34, c("red", 3))
    cv.px(40, 27, c("wood", 4))
    cv.vline(42, 27, 34, c("yellow", 4))
    cv.px(42, 26, c("kuro", 2))
    cv.vline(44, 29, 34, c("blue", 4))
    cv.px(44, 28, c("white", 6))
    cv.vline(41, 29, 34, c("teal", 4))
    # Cylindrical metal umbrella bucket (x=39..45, y=34..44)
    cv.rect(39, 34, 45, 44, c("steel", 0))
    cv.hline(40, 44, 34, c("steel", 5))
    cv.rect(40, 35, 44, 43, c("steel", 3))
    cv.vline(41, 35, 43, c("steel", 5))
    cv.hline(40, 44, 39, c("blue", 3))

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c13-shoe-repair-bth (3x3 = 48x48, Form-Class A)
#    인도 구두수선·열쇠복사 미니부스
# ---------------------------------------------------------------------------
def gen_shoe_repair_bth() -> Image.Image:
    cv = Canvas(3, 3)

    # Bottom-right ground shadow
    cv.rect(5, 45, 45, 46, c("asphalt", 0))
    cv.rect(42, 39, 46, 45, c("asphalt", 0))

    # Dark steel base plinth (x=3..41, y=43..45)
    cv.rect(3, 43, 41, 45, c("cha", 0))
    cv.hline(4, 40, 43, c("steel", 3))
    cv.hline(4, 40, 44, c("steel", 1))

    # Main Nostalgic Warm Bronze-Brown Korean Cobbler Kiosk (x=3..41, y=3..43)
    cv.rect(3, 4, 41, 43, c("cha", 0))

    # Class-A 3/4 Roof Plane (y=3..10 -> 8px deep 3/4 metal roof!)
    cv.rect(2, 3, 42, 10, c("cha", 0))
    cv.rect(3, 4, 41, 9, c("cha", 5))
    cv.hline(3, 40, 4, c("cha", 6))
    cv.vline(3, 4, 9, c("cha", 6))
    # Recessed galvanized/tan roof slab with standing seams
    cv.rect(5, 5, 39, 8, c("cha", 4))
    for rx in range(9, 36, 6):
        cv.vline(rx, 5, 8, c("cha", 3))
        cv.vline(rx + 1, 5, 8, c("cha", 6))
    # Small stovepipe / vent stack on right roof (x=34..37, y=1..6)
    cv.rect(34, 2, 37, 6, c("steel", 1))
    cv.rect(35, 2, 36, 6, c("steel", 4))
    cv.hline(33, 38, 1, c("steel", 3))
    cv.hline(34, 37, 1, c("steel", 5))

    # Crisp 1px roof front lip (y=10)
    cv.hline(2, 42, 10, c("cha", 7))

    # Classic Cream Signboard Fascia: Brass Key Icon + "구두·열쇠" + Dress Shoe Icon (y=11..17)
    cv.rect(3, 11, 41, 17, c("cha", 1))
    cv.rect(5, 12, 39, 16, c("cream", 6))
    cv.hline(5, 39, 16, c("cream", 4))
    # Left golden brass key icon (x=7..13, y=13..15)
    cv.rect(7, 13, 9, 15, c("yellow", 3))
    cv.px(8, 14, c("cream", 6))  # key bow hole
    cv.hline(10, 13, 14, c("yellow", 3))
    cv.px(12, 15, c("yellow", 2))
    cv.px(13, 15, c("yellow", 2))
    # Center varied crimson/brown Korean sign strokes ("구 두 · 열 쇠")
    # '구' (x=15..17)
    cv.hline(15, 17, 13, c("red", 2))
    cv.px(17, 14, c("red", 2))
    cv.hline(15, 17, 15, c("cha", 1))
    cv.px(16, 15, c("red", 2))
    # '두' (x=19..21)
    cv.hline(19, 21, 13, c("red", 2))
    cv.hline(19, 21, 14, c("cha", 1))
    cv.px(20, 15, c("red", 2))
    # '·' (x=23)
    cv.px(23, 14, c("red", 3))
    # '열' (x=25..27)
    cv.px(25, 13, c("red", 2))
    cv.px(25, 14, c("cha", 1))
    cv.vline(27, 13, 14, c("red", 2))
    cv.hline(25, 27, 15, c("cha", 1))
    # '쇠' (x=29..30)
    cv.px(29, 13, c("red", 2))
    cv.px(29, 15, c("cha", 1))
    cv.vline(30, 13, 15, c("red", 2))
    # Right classic brown leather shoe icon (x=31..37, y=13..15)
    cv.rect(32, 13, 34, 15, c("wood", 3))
    cv.rect(32, 14, 37, 15, c("wood", 2))
    cv.px(36, 14, c("wood", 4))

    # 1px under-sign eave shadow (y=18)
    cv.hline(3, 41, 18, c("cha", 0))

    # Booth Corner Walls & Brushed Aluminum Sliding Window Frame (y=19..33)
    cv.rect(4, 19, 6, 42, c("cha", 3))
    cv.vline(4, 19, 42, c("cha", 4))
    cv.rect(38, 19, 40, 42, c("cha", 2))
    cv.frame(7, 19, 37, 32, c("steel", 4))
    cv.vline(21, 19, 32, c("steel", 5))  # sliding glass sash divider

    # Left Window Bay (x=8..20, y=20..31): Hanging Brass & Silver Key Pegboard + Key Cutter!
    cv.rect(8, 20, 20, 31, c("darkwood", 2))
    # Neat rows of gleaming gold & silver keys hanging on hooks
    for ky in (21, 25):
        for idx, kx in enumerate(range(9, 20, 2)):
            kcol = c("yellow", 4) if (idx + ky) % 2 == 0 else c("steel", 5)
            khi = c("yellow", 5) if (idx + ky) % 2 == 0 else c("white", 6)
            cv.px(kx, ky, khi)
            cv.px(kx, ky + 1, kcol)
            cv.px(kx, ky + 2, kcol)
    # Compact blue/silver key-duplicating machine on lower left counter (x=10..17, y=28..31)
    cv.rect(10, 29, 17, 31, c("blue", 3))
    cv.rect(11, 28, 12, 29, c("yellow", 4))  # brass cutter wheel
    cv.rect(15, 28, 16, 29, c("steel", 5))   # vise clamp
    # Diagonal glass reflection on left sliding pane
    cv.px(9, 22, c("glass", 6))
    cv.px(10, 23, c("glass", 5))
    cv.px(11, 24, c("glass", 5))

    # Right Open Work Window (x=22..36, y=20..31): Warm Cobbler Lamp, Shoe Shelves & Anvil Last
    cv.rect(22, 20, 36, 31, c("wood", 1))
    # Hanging warm task lamp
    cv.hline(26, 28, 20, c("green", 3))
    cv.hline(26, 28, 21, c("yellow", 5))
    # Upper wooden shelf inside booth with repaired leather shoes (y=23..25)
    cv.hline(23, 35, 25, c("wood", 4))
    cv.rect(24, 23, 26, 24, c("kuro", 2))   # black oxford
    cv.rect(28, 23, 30, 24, c("wood", 4))   # tan loafer
    cv.rect(32, 23, 34, 24, c("red", 2))    # burgundy heel
    # Cobbler cast-iron shoe anvil last & polish tins at workbench (y=27..31)
    cv.rect(24, 28, 26, 29, c("steel", 3))
    cv.vline(25, 29, 31, c("steel", 2))
    cv.rect(30, 29, 31, 30, c("red", 3))     # red polish tin
    cv.rect(32, 29, 33, 30, c("yellow", 4))  # wax tin
    cv.rect(34, 29, 35, 30, c("blue", 4))

    # 3/4 Projecting Front Sill Counter with Polished Shoes on Display (x=3..39, y=32..35)
    cv.rect(3, 32, 39, 34, c("wood", 5))
    cv.hline(3, 39, 32, c("cedar", 6))
    cv.hline(3, 39, 35, c("cha", 0))
    # Display pairs of polished shoes + key-copy mini plaque on sill
    cv.rect(6, 31, 10, 33, c("yellow", 4))   # mini yellow "열쇠 OK" card
    cv.hline(7, 9, 32, c("kuro", 1))
    # Pair of glossy black shoes (x=23..28, y=31..33)
    cv.rect(23, 31, 25, 33, c("kuro", 1))
    cv.px(24, 31, c("steel", 5))
    cv.rect(26, 31, 28, 33, c("kuro", 2))
    # Pair of chestnut leather boots (x=31..36, y=30..33)
    cv.rect(31, 30, 33, 33, c("wood", 3))
    cv.px(32, 31, c("wood", 5))
    cv.rect(34, 30, 36, 33, c("wood", 4))

    # Lower Warm-Brown Paneling with Cream Inset Molding (y=36..42)
    cv.rect(4, 36, 38, 42, c("cha", 3))
    cv.frame(6, 37, 20, 41, c("cha", 1))
    cv.rect(7, 38, 19, 40, c("cream", 3))
    cv.frame(23, 37, 36, 41, c("cha", 1))
    cv.rect(24, 38, 35, 40, c("cream", 3))

    # Small outdoor cobbler stool / buffing toolbox tucked beside right wall (x=40..45, y=35..44)
    cv.rect(40, 35, 45, 38, c("wood", 0))
    cv.rect(41, 35, 44, 37, c("cedar", 4))  # 3px 3/4 wooden stool top
    cv.hline(41, 44, 35, c("cedar", 5))
    cv.rect(40, 39, 41, 44, c("wood", 2))
    cv.rect(44, 39, 45, 44, c("wood", 1))
    cv.hline(41, 44, 41, c("wood", 2))

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c13-gas-meter-bank (2x2 = 32x32, Form-Class B)
#    건물 외벽 도시가스 계량기 & 배관
# ---------------------------------------------------------------------------
def gen_gas_meter_bank() -> Image.Image:
    cv = Canvas(2, 2)

    # Subtle ground contact shadow around riser pipes at base
    cv.rect(3, 29, 10, 30, c("asphalt", 0))
    cv.rect(24, 29, 29, 30, c("asphalt", 0))

    # Horizontal galvanized steel Unistrut wall mounting rails (thin Class-B wall brackets)
    for ry in (7, 22):
        cv.rect(2, ry, 29, ry + 2, c("steel", 1))
        cv.hline(3, 28, ry, c("steel", 5))
        cv.hline(3, 28, ry + 1, c("steel", 3))

    # Main vertical Korean city-gas safety-yellow supply riser pipe (x=4..6, y=1..30)
    cv.rect(3, 1, 7, 30, c("yellow", 0))
    cv.vline(4, 1, 29, c("yellow", 5))
    cv.vline(5, 1, 29, c("yellow", 4))
    cv.vline(6, 1, 29, c("yellow", 2))
    # Top pipe collar & base concrete sleeve
    cv.rect(3, 1, 7, 2, c("yellow", 3))
    cv.hline(4, 6, 1, c("yellow", 5))
    cv.rect(2, 27, 8, 30, c("concrete", 1))
    cv.rect(3, 27, 7, 28, c("concrete", 4))
    # Pipe U-clamps & red quarter-turn main shutoff valve handle
    cv.hline(3, 7, 8, c("steel", 3))
    cv.hline(3, 7, 23, c("steel", 3))
    cv.rect(3, 15, 7, 17, c("steel", 4))
    cv.rect(6, 15, 9, 16, c("red", 3))  # red ball-valve lever
    cv.px(7, 15, c("red", 4))

    # Upper yellow horizontal gas header manifold (x=6..23, y=4..6)
    cv.rect(6, 3, 24, 6, c("yellow", 0))
    cv.hline(6, 23, 4, c("yellow", 5))
    cv.hline(6, 23, 5, c("yellow", 3))

    # Twin Protruding Die-Cast Gas Meters (x=8..15 and x=17..24, y=11..24)
    # Each meter has 3/4 top cap (4px deep: y=11..14) + twin union nuts + front counter window!
    for mx in (8, 17):
        # Twin vertical drop pipes + brass union nuts + mini red valve
        for px_off, is_inlet in ((1, True), (5, False)):
            px_c = mx + px_off
            cv.vline(px_c, 6, 11, c("yellow", 4))
            cv.vline(px_c + 1, 6, 11, c("yellow", 2))
            if is_inlet:
                cv.rect(px_c, 8, px_c + 2, 8, c("red", 3))  # individual shutoff cock
            # Brass hexagonal union nut at y=10..11
            cv.rect(px_c, 10, px_c + 1, 11, c("steel", 5))

        # Gas meter outer contour (x=mx..mx+7, y=11..24)
        cv.rect(mx, 11, mx + 7, 24, c("steel", 0))
        # 3/4 Top plane of diaphragm gas meter (y=11..14 -> 4px deep top!)
        cv.rect(mx + 1, 11, mx + 6, 13, c("steel", 5))
        cv.hline(mx + 1, mx + 5, 11, c("steel", 6))
        cv.hline(mx + 1, mx + 6, 14, c("steel", 6))  # front top edge
        # Front vertical meter body (y=15..23)
        cv.rect(mx + 1, 15, mx + 6, 23, c("steel", 3))
        cv.vline(mx + 1, 15, 23, c("steel", 4))
        cv.hline(mx + 1, mx + 6, 19, c("steel", 2))  # crimped center flange
        # Odometer index window (white + red decimal digit)
        cv.rect(mx + 2, 16, mx + 5, 18, c("kuro", 1))
        cv.rect(mx + 2, 16, mx + 4, 17, c("white", 6))
        cv.px(mx + 5, 16, c("red", 3))
        cv.px(mx + 3, 17, c("kuro", 2))
        # Blue/yellow inspection sticker on lower bowl
        cv.rect(mx + 2, 21, mx + 4, 22, c("blue", 4))
        cv.px(mx + 5, 21, c("yellow", 4))

        # Outgoing thin copper/steel consumer gas pipe going up/into wall behind
        cv.vline(mx + 4, 24, 26, c("steel", 3))

    # Right Side: Slim Class-B Telemetry / Gas-Leak Cutoff Conduit Box (x=25..30, y=9..21)
    cv.rect(25, 9, 30, 21, c("concrete", 0))
    # Slim 2px 3/4 top bezel (Class B thin wall box!)
    cv.rect(26, 9, 29, 10, c("concrete", 6))
    cv.rect(26, 11, 29, 20, c("concrete", 4))
    cv.vline(26, 11, 20, c("concrete", 5))
    # Green power LED, yellow lightning warning dot & grey conduit drop pipe
    cv.px(27, 13, c("green", 4))
    cv.px(28, 13, c("red", 3))
    cv.rect(27, 15, 28, 17, c("yellow", 4))
    # Flexible conduit pipe dropping to ground (x=26..27, y=21..29)
    cv.vline(26, 21, 29, c("steel", 4))
    cv.vline(27, 21, 29, c("steel", 2))
    for cy in range(22, 29, 2):
        cv.px(26, cy, c("steel", 3))

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c13-ac-outdoor-stack (2x3 = 32x48, Form-Class A)
#    골목 에어컨 실외기 2단 거치대
# ---------------------------------------------------------------------------
def gen_ac_outdoor_stack() -> Image.Image:
    cv = Canvas(2, 3)

    # Bottom-right contact shadow
    cv.rect(4, 45, 29, 46, c("asphalt", 0))
    cv.rect(26, 41, 29, 45, c("asphalt", 0))

    # Heavy galvanized angle-iron 2-tier rack legs & feet (x=2..25, y=7..45)
    for lx in (3, 24):
        cv.vline(lx, 8, 45, c("steel", 1))
        cv.vline(lx + 1, 8, 45, c("steel", 4))
    # Black rubber anti-vibration foot pads
    cv.rect(2, 44, 6, 45, c("kuro", 0))
    cv.hline(3, 5, 44, c("kuro", 2))
    cv.rect(22, 44, 26, 45, c("kuro", 0))
    cv.hline(23, 25, 44, c("kuro", 2))

    def draw_ac_unit(y_top: int, show_full_top: bool, brand_col: tuple[int, int, int, int]) -> None:
        if show_full_top:
            # Class-A 6px deep 3/4 Top Plane (y=y_top..y_top+5)
            cv.rect(4, y_top, 24, y_top + 6, c("coolwhite", 0))
            cv.rect(5, y_top + 1, 23, y_top + 5, c("white", 5))
            cv.hline(5, 22, y_top + 1, c("white", 6))
            cv.vline(5, y_top + 1, y_top + 5, c("white", 6))
            # Stamped sheet-metal top stiffening ribs & slight urban dust
            cv.rect(7, y_top + 2, 16, y_top + 4, c("coolwhite", 4))
            cv.hline(8, 15, y_top + 3, c("white", 5))
            cv.rect(19, y_top + 2, 22, y_top + 4, c("coolwhite", 4))
            # Crisp 1px front bevel edge + 1px shadow seam
            cv.hline(4, 24, y_top + 6, c("white", 6))
            yf = y_top + 7
        else:
            # Lower unit: 3px shaded 3/4 top strip peeking beneath rack shelf
            cv.rect(4, y_top, 24, y_top + 2, c("coolwhite", 1))
            cv.hline(5, 23, y_top + 1, c("coolwhite", 3))
            cv.hline(4, 24, y_top + 2, c("coolwhite", 4))
            yf = y_top + 3

        # Front vertical condenser cabinet (yf .. yf+13, height 14px)
        cv.rect(4, yf, 24, yf + 13, c("coolwhite", 0))
        cv.rect(5, yf, 23, yf + 12, c("white", 4))
        cv.vline(5, yf, yf + 12, c("white", 5))
        cv.vline(18, yf, yf + 12, c("coolwhite", 2))  # service panel seam

        # Left Dark Circular Fan Shroud & Wire Guard Grille (cx=11.5, cy=yf+6)
        cv.ellipse(11.5, yf + 6.0, 5.2, 5.2, c("kuro", 0))
        cv.ellipse(11.5, yf + 6.0, 4.4, 4.4, c("kuro", 1))
        # Subtle 3-blade fan silhouette inside cavity
        for bx, by in ((10, yf + 4), (11, yf + 4), (13, yf + 5), (14, yf + 6),
                       (10, yf + 8), (11, yf + 9), (9, yf + 6)):
            cv.px(bx, by, c("steel", 2))
        # Center fan motor hub
        cv.rect(11, yf + 5, 12, yf + 7, c("steel", 3))
        cv.px(11, yf + 6, c("steel", 5))
        # Horizontal protective wire grille bars across shroud
        for gy in range(yf + 2, yf + 11, 2):
            for gx in range(7, 17):
                dx = (gx - 11.5) / 5.0
                dy = (gy - (yf + 6.0)) / 5.0
                if dx * dx + dy * dy <= 0.95:
                    cv.px(gx, gy, c("coolwhite", 2) if gx > 13 else c("coolwhite", 3))

        # Right Service Panel: Brand logo badge, louvers & weathered screw rust
        cv.rect(20, yf + 1, 22, yf + 2, brand_col)
        cv.px(20, yf + 1, c("white", 6))
        for ly in (yf + 5, yf + 7, yf + 9):
            cv.hline(20, 22, ly, c("coolwhite", 1))
        # Slight weathered rust stain near lower corner bolt
        cv.px(22, yf + 11, c("rooftile", 3))
        cv.px(22, yf + 12, c("cream", 2))

    # Draw Upper AC Unit (y=2..22)
    draw_ac_unit(2, show_full_top=True, brand_col=c("blue", 3))

    # Middle Steel Rack Support Crossbar (y=23..25)
    cv.rect(3, 23, 25, 24, c("steel", 2))
    cv.hline(3, 25, 23, c("steel", 5))
    cv.hline(4, 24, 25, c("kuro", 0))

    # Draw Lower AC Unit (y=26..42)
    draw_ac_unit(26, show_full_top=False, brand_col=c("red", 3))

    # Lower Steel Rack Crossbar (y=42..43)
    cv.hline(3, 25, 43, c("steel", 3))

    # Right-side Wrapped Foam Refrigerant Pipes & Drain Hose Bundle (x=25..29, y=13..44)
    # Upper brass valve cover + foam pipe curving into main vertical bundle
    cv.rect(24, 15, 26, 18, c("steel", 3))
    cv.rect(26, 16, 28, 43, c("cream", 0))
    cv.vline(26, 16, 43, c("cream", 5))
    cv.vline(27, 16, 43, c("cream", 3))
    # Lower AC pipe branch merging at y=34..37
    cv.rect(24, 35, 26, 37, c("steel", 3))
    cv.px(25, 36, c("rooftile", 4))  # copper flare peek
    # Vinyl tape bands along foam insulation bundle + black drain hose drop
    for ty in range(19, 43, 4):
        cv.hline(26, 27, ty, c("concrete", 3))
    cv.vline(28, 22, 44, c("kuro", 2))
    cv.px(29, 44, c("glass", 4))  # tiny condensation water droplet at drain tip!

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c13-water-drain-grate (2x1 = 32x16, Form-Class C)
#     도로변 빗물받이 스틸 그레이팅
# ---------------------------------------------------------------------------
def gen_water_drain_grate() -> Image.Image:
    cv = Canvas(2, 1)

    # Outer 3/4 granite curb & asphalt gutter surround (x=1..30, y=1..14)
    # North granite curb block edge (3/4 top + vertical curb drop into gutter: y=1..4)
    cv.rect(1, 1, 30, 4, c("pavement", 1))
    cv.hline(2, 29, 1, c("pavement", 5))
    cv.hline(2, 29, 2, c("pavement", 4))
    cv.vline(15, 1, 3, c("pavement", 2))  # curb stone mortar joint
    cv.hline(2, 29, 3, c("pavement", 2))  # vertical curb face
    cv.hline(2, 29, 4, c("asphalt", 0))   # curb base shadow in gutter

    # Concrete/asphalt gutter basin rim around steel grate (x=2..29, y=5..14)
    cv.rect(2, 5, 29, 14, c("asphalt", 1))
    cv.hline(3, 28, 14, c("asphalt", 2))

    # Galvanized Steel Grating Frame (x=4..27, y=5..13)
    cv.rect(4, 5, 27, 13, c("steel", 1))
    cv.frame(4, 5, 27, 13, c("steel", 4))
    cv.hline(4, 26, 5, c("steel", 6))
    cv.vline(4, 5, 12, c("steel", 5))
    cv.hline(5, 27, 13, c("steel", 3))

    # Dark subterranean stormwater pit cavity (x=5..26, y=6..12)
    cv.rect(5, 6, 26, 12, c("glass", 0))
    # Subtle dark water sheen glints deep inside pit
    cv.hline(9, 12, 11, c("glass", 2))
    cv.px(10, 11, c("glass", 4))
    cv.hline(19, 21, 8, c("glass", 2))

    # Crisp Slotted Galvanized Bearing Bars (7 vertical bars + central twisted cross-rod at y=9)
    cv.hline(5, 26, 9, c("steel", 3))
    for bx in range(7, 26, 3):
        cv.vline(bx, 6, 12, c("steel", 4))
        cv.px(bx, 6, c("steel", 6))
        cv.px(bx, 9, c("steel", 5))
    # Central dividing grate seam (two 1x1 grate panels side-by-side: x=15..16)
    cv.vline(15, 5, 13, c("steel", 2))
    cv.vline(16, 5, 13, c("steel", 5))

    # Couple of Fallen Autumn Leaves resting naturally on the steel grate!
    # 1) Crimson-orange maple leaf on upper-left bars (x=7..10, y=6..8)
    cv.px(8, 6, c("red", 4))
    cv.px(7, 7, c("orange", 4))
    cv.px(8, 7, c("red", 3))
    cv.px(9, 7, c("orange", 4))
    cv.px(8, 8, c("maple", 3))
    cv.px(10, 8, c("orange", 3))

    # 2) Golden-yellow ginkgo leaf near lower-right corner (x=21..24, y=10..12)
    cv.px(22, 10, c("yellow", 5))
    cv.px(23, 10, c("yellow", 4))
    cv.px(21, 11, c("yellow", 4))
    cv.px(22, 11, c("yellow", 3))
    cv.px(23, 11, c("orange", 4))
    cv.px(24, 12, c("yellow", 2))

    return cv.img


GENERATORS = [
    ("mo2k-c13-fire-hydrant-red", 1, 2, "C", gen_fire_hydrant_red),
    ("mo2k-c13-transformer-box", 2, 2, "A", gen_transformer_box),
    ("mo2k-c13-phone-booth-mod", 2, 3, "A", gen_phone_booth_mod),
    ("mo2k-c13-phone-booth-red", 2, 3, "A", gen_phone_booth_red),
    ("mo2k-c13-manhole-steam", 2, 1, "C", gen_manhole_steam),
    ("mo2k-c13-street-newsstand", 3, 3, "A", gen_street_newsstand),
    ("mo2k-c13-shoe-repair-bth", 3, 3, "A", gen_shoe_repair_bth),
    ("mo2k-c13-gas-meter-bank", 2, 2, "B", gen_gas_meter_bank),
    ("mo2k-c13-ac-outdoor-stack", 2, 3, "A", gen_ac_outdoor_stack),
    ("mo2k-c13-water-drain-grate", 2, 1, "C", gen_water_drain_grate),
]


def verify_image(sprite_id: str, img: Image.Image, exp_w: int, exp_h: int) -> dict[str, int]:
    assert img.size == (exp_w * 16, exp_h * 16), f"{sprite_id}: size {img.size} != {(exp_w*16, exp_h*16)}"
    pv = 0
    av = 0
    pure_black = 0
    opaque = 0
    raw = img.tobytes()
    for i in range(0, len(raw), 4):
        r, g, b, a = raw[i], raw[i + 1], raw[i + 2], raw[i + 3]
        if a == 0:
            continue
        if a != 255:
            av += 1
        opaque += 1
        if (r, g, b) == (0, 0, 0):
            pure_black += 1
        if (r, g, b) not in ALLOWED_RGB:
            pv += 1
    assert pv == 0 and av == 0 and pure_black == 0 and opaque > 0, (
        f"{sprite_id} failed: pv={pv}, av={av}, black={pure_black}, opaque={opaque}"
    )
    return {"opaque": opaque, "pv": pv, "av": av, "black": pure_black}


def render_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 256
    header_h = 44
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c13_b03 (4x QA Sheet | fable-city | pv=0 av=0 black=0)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 10
        cy1 = cy0 + cell_h - 10

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(42, 44, 58, 255), outline=(84, 88, 108, 255), width=1)

        # Subtle 16px*4 = 64px tile checkerboard stage inside card
        scaled = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        stage_x = cx0 + (cell_w - 10 - scaled.width) // 2
        stage_y = cy0 + 18 + (192 - scaled.height) // 2

        for ty in range(ht):
            for tx in range(wt):
                bx0 = stage_x + tx * 64
                by0 = stage_y + ty * 64
                bg = (58, 60, 76, 255) if (tx + ty) % 2 == 0 else (50, 52, 66, 255)
                draw.rectangle([bx0, by0, bx0 + 63, by0 + 63], fill=bg)

        # Left 4px-per-pixel ruler ticks every 4 source px (16 scaled px)
        for py in range(0, img.height + 1, 4):
            ry = stage_y + py * 4
            tick_col = (164, 220, 192, 255) if py % 16 == 0 else (112, 118, 140, 255)
            draw.line([stage_x - 6, ry, stage_x - 2, ry], fill=tick_col, width=1)

        sheet.alpha_composite(scaled, (stage_x, stage_y))

        short_id = sid.replace("mo2k-c13-", "")
        draw.text((cx0 + 8, cy1 - 32), short_id, fill=(242, 238, 234, 255), font=font)
        badge_col = (104, 188, 116, 255) if fcls == "A" else ((108, 152, 204, 255) if fcls == "B" else (236, 208, 96, 255))
        draw.text(
            (cx0 + 8, cy1 - 17),
            f"{wt}x{ht} ({img.width}x{img.height}px)  Class {fcls}",
            fill=badge_col,
            font=font,
        )

    out_path = BATCH_DIR / "preview_4x.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    with open(CATALOG_PATH, "r", encoding="utf-8") as f:
        cat_items = {it["id"]: it for it in json.load(f)["batches"]["c13_b03"]["items"]}

    assert len(GENERATORS) == len(cat_items) == 10
    rendered: list[tuple[str, int, int, str, Image.Image]] = []

    for sid, wt, ht, fcls, fn in GENERATORS:
        meta = cat_items[sid]
        assert (meta["w"], meta["h"], meta["formClass"]) == (wt, ht, fcls), f"Catalog mismatch for {sid}"
        img = fn()
        stats = verify_image(sid, img, wt, ht)
        out_file = PIECES_DIR / f"{sid}.png"
        img.save(out_file)
        rendered.append((sid, wt, ht, fcls, img))
        print(f"PASS {sid:28s} {img.width:2d}x{img.height:2d} Class {fcls} opaque={stats['opaque']} pv=0 av=0 black=0")

    preview_path = render_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {preview_path}")


if __name__ == "__main__":
    main()
