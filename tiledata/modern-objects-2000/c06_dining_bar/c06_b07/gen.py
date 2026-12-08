#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c06_b07
(푸드트럭·야시장·노점 기물 10종)
Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
"""

from __future__ import annotations

import json
import math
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


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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
        c: tuple[int, int, int, int],
        corners: bool = True,
    ) -> None:
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y0, c)
        self.hline(x0 + (0 if corners else 1), x1 - (0 if corners else 1), y1, c)
        self.vline(x0, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)
        self.vline(x1, y0 + (0 if corners else 1), y1 - (0 if corners else 1), c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.01)
                dy = (y - cy) / max(ry, 0.01)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def wheel(
        self,
        cx: int,
        cy: int,
        r: int,
        tire: tuple[int, int, int, int],
        rim: tuple[int, int, int, int],
        hub: tuple[int, int, int, int],
        spoke: tuple[int, int, int, int] | None = None,
    ) -> None:
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= r * r + 1:
                    if d2 >= (r - 1) ** 2:
                        self.set(x, y, tire)
                    else:
                        self.set(x, y, rim)
        if spoke is not None:
            self.hline(cx - r + 1, cx + r - 1, cy, spoke)
            self.vline(cx, cy - r + 1, cy + r - 1, spoke)
            if r >= 4:
                self.set(cx - 2, cy - 2, spoke)
                self.set(cx + 2, cy - 2, spoke)
                self.set(cx - 2, cy + 2, spoke)
                self.set(cx + 2, cy + 2, spoke)
        self.set(cx, cy, hub)

    def save(self, name: str) -> Path:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: bad alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette {(r,g,b)} at ({x},{y})"
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c06-foodtruck-counter (4x2 = 64x32, Class A)
# Vibrant mint-and-cream food-truck side serving counter with flip-up awning,
# menu chalkboard, and condiment bottles
# ---------------------------------------------------------------------------
def draw_foodtruck_counter() -> Path:
    c = Canvas(64, 32)
    teal = P["teal"]
    cream = P["cream"]
    steel = P["steel"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]
    red = P["red"]
    yellow = P["yellow"]
    orange = P["orange"]
    green = P["green"]
    wood = P["wood"]
    cedar = P["cedar"]
    white = P["white"]

    # Ground contact shadow (bottom-right bias)
    c.rect(3, 30, 62, 31, asphalt[0])
    c.hline(4, 61, 29, asphalt[1])
    c.set(2, 30, asphalt[1])
    c.set(62, 31, asphalt[1])

    # Main truck box silhouette (strict orthographic vertical edges x=2..61)
    # 3/4 Roof top plane (y=1..6 -> 6px deep flat roof!)
    c.rect(2, 1, 61, 6, teal[4])
    c.hline(3, 60, 1, teal[2])
    c.hline(3, 60, 2, teal[5])  # top-left sun highlight
    c.hline(3, 35, 3, teal[5])
    # Roof AC / vent hatch detail on left roof so 3/4 top plane reads unmistakably
    c.rect(6, 2, 14, 5, cream[5])
    c.box_outline(6, 2, 14, 5, steel[2])
    c.hline(7, 13, 3, white[6])
    # Chrome roof molding front lip (y=6..7)
    c.hline(2, 61, 6, steel[6])
    c.hline(2, 61, 7, teal[1])

    # Upper cream body wall (y=8..19)
    c.rect(2, 8, 61, 19, cream[5])
    c.Rect_shade = cream[4]
    c.vline(60, 8, 19, cream[3])
    c.hline(3, 60, 8, cream[3])  # eave shadow under roof molding

    # Left panel: Framed menu chalkboard (x=4..16, y=9..18)
    c.rect(4, 9, 16, 18, wood[2])
    c.box_outline(4, 9, 16, 18, wood[0])
    c.hline(5, 15, 9, cedar[4])
    c.vline(4, 9, 17, cedar[3])
    c.rect(5, 10, 15, 17, kuro[1])
    # Chalkboard menu header & items
    c.hline(6, 10, 11, yellow[4])  # "MENU"
    c.set(13, 11, teal[5])
    # Mini burger/taco pixel icon
    c.hline(6, 8, 13, orange[4])
    c.hline(6, 8, 14, green[4])
    c.hline(10, 14, 13, white[5])
    c.hline(10, 13, 14, cream[4])
    c.hline(6, 11, 16, white[5])
    c.hline(13, 14, 16, yellow[4])

    # Flip-up serving hatch awning projecting over window (x=18..60, y=3..9)
    # 5px 3/4 striped awning slope (y=3..7) + 1px front lip (y=8) + 1px scalloped trim (y=9)
    for x in range(19, 60):
        stripe = ((x - 19) // 4) % 2
        for y in range(3, 8):
            if stripe == 0:
                col = teal[5] if y <= 4 else (teal[4] if y <= 6 else teal[3])
            else:
                col = white[6] if y <= 4 else (cream[6] if y <= 6 else cream[5])
            c.set(x, y, col)
        # Front lip & scalloped valance
        c.set(x, 8, teal[2] if stripe == 0 else cream[3])
        if x % 2 == 0:
            c.set(x, 9, teal[3] if stripe == 0 else cream[4])
    c.hline(19, 59, 2, teal[1])
    c.vline(18, 3, 8, teal[1])
    c.vline(60, 3, 8, teal[1])

    # Open serving window interior (x=20..58, y=10..16)
    c.rect(20, 10, 58, 16, kuro[0])
    c.rect(21, 10, 57, 15, kuro[1])
    # Warm overhead kitchen LED strip inside window
    c.hline(23, 55, 10, yellow[5])
    c.hline(24, 54, 11, orange[3])
    # Interior kitchen back-wall stainless hood & shelves
    c.rect(22, 12, 34, 15, steel[2])
    c.hline(22, 34, 12, steel[4])
    # Stacks of cups & paper food containers inside
    c.rect(37, 11, 39, 15, cream[5])
    c.hline(37, 39, 11, white[6])
    c.rect(41, 12, 43, 15, red[3])
    # Warming pan / order pass inside right
    c.rect(46, 13, 55, 15, steel[3])
    c.hline(47, 50, 12, orange[4])
    c.hline(52, 54, 12, yellow[4])

    # Hydraulic gas struts supporting flip-up awning
    c.vline(20, 9, 14, steel[2])
    c.vline(58, 9, 14, steel[2])
    c.set(20, 10, steel[5])
    c.set(58, 10, steel[5])

    # Projecting 3/4 stainless serving counter shelf (x=18..60, y=15..19)
    # 4px deep horizontal stainless plane (y=15..18) + 1px front lip (y=19) + 1px shadow (y=20)
    c.rect(18, 15, 60, 18, steel[5])
    c.hline(19, 59, 15, steel[3])
    c.hline(19, 59, 16, steel[6])  # top-left bright specular reflection
    c.hline(18, 60, 19, steel[4])  # front edge
    c.vline(18, 15, 19, steel[1])
    c.vline(60, 15, 19, steel[1])

    # Props on serving counter:
    # 1) Red ketchup, yellow mustard, green hot sauce squeeze bottles (x=22..29)
    c.rect(22, 13, 23, 16, red[3])
    c.set(22, 12, red[4])
    c.set(23, 17, steel[3])  # bottle shadow
    c.rect(25, 13, 26, 16, yellow[4])
    c.set(25, 12, yellow[5])
    c.set(26, 17, steel[3])
    c.rect(28, 14, 29, 16, green[3])
    c.set(28, 13, green[5])

    # 2) Napkin dispenser & silver service bell (x=33..40)
    c.rect(33, 14, 36, 17, steel[3])
    c.rect(34, 14, 35, 16, white[6])
    c.hline(38, 40, 16, steel[6])
    c.set(39, 15, yellow[4])

    # 3) Two vibrant street-food burger/taco baskets ready for pickup (x=44..56)
    c.rect(44, 15, 49, 17, red[3])
    c.hline(45, 48, 14, orange[4])
    c.set(46, 14, green[4])
    c.set(48, 15, yellow[5])  # fries
    c.rect(51, 15, 56, 17, red[3])
    c.hline(52, 55, 14, yellow[4])
    c.set(53, 14, red[4])

    # Lower mint-green corrugated truck skirt (y=20..29)
    c.rect(2, 20, 61, 28, teal[3])
    c.hline(3, 60, 20, teal[1])  # under-counter & trim shadow
    c.hline(18, 60, 20, teal[0])  # deeper shadow directly under projecting shelf
    c.hline(19, 59, 21, teal[1])
    # Chrome waist belt strip on left panel
    c.hline(3, 17, 20, steel[6])
    # Vertical corrugated mint ribs across lower body
    for x in range(4, 60, 3):
        y_start = 22 if x >= 18 else 21
        c.vline(x, y_start, 27, teal[4])
        c.vline(x + 1, y_start, 27, teal[2])
    # Service vent louver panel on lower left (x=6..14, y=23..26)
    c.rect(6, 23, 14, 26, teal[2])
    c.hline(7, 13, 24, teal[0])
    c.hline(7, 13, 26, teal[0])

    # Chrome bottom bumper trim & truck side outline
    c.hline(2, 61, 28, steel[5])
    c.hline(2, 61, 29, steel[2])
    c.vline(2, 2, 29, teal[0])
    c.vline(61, 2, 29, teal[0])
    c.set(2, 1, TRANSPARENT)
    c.set(61, 1, TRANSPARENT)
    c.set(3, 1, teal[1])
    c.set(60, 1, teal[1])

    return c.save("mo2k-c06-foodtruck-counter")


# ---------------------------------------------------------------------------
# 2. mo2k-c06-churro-crepe-cart (3x2 = 48x32, Class A)
# Charming striped-awning street dessert cart with round crepe griddle,
# nutella jars, and golden churros
# ---------------------------------------------------------------------------
def draw_churro_crepe_cart() -> Path:
    c = Canvas(48, 32)
    red = P["red"]
    pink = P["pink"]
    cream = P["cream"]
    white = P["white"]
    cedar = P["cedar"]
    wood = P["wood"]
    darkwood = P["darkwood"]
    kuro = P["kuro"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.rect(5, 30, 45, 31, asphalt[0])
    c.hline(6, 44, 29, asphalt[1])

    # Rectangular 3/4 striped awning (x=4..44, y=1..9 — strictly vertical left/right!)
    # 6px visible 3/4 canopy roof plane (y=1..6) + 1px front bar (y=7) + 2px scalloped fringe (y=8..9)
    for x in range(4, 45):
        stripe = ((x - 4) // 4) % 2
        for y in range(1, 7):
            if stripe == 0:
                col = red[4] if y <= 2 else (red[3] if y <= 5 else red[2])
            else:
                col = white[6] if y <= 2 else (cream[6] if y <= 5 else cream[5])
            c.set(x, y, col)
        c.set(x, 7, red[2] if stripe == 0 else cream[4])
        c.set(x, 8, red[3] if stripe == 0 else cream[5])
        if (x - 4) % 4 in (1, 2):
            c.set(x, 9, red[1] if stripe == 0 else cream[3])
    # Awning outline (material colored)
    c.hline(5, 43, 1, red[1])
    c.vline(4, 2, 8, red[1])
    c.vline(44, 2, 8, red[1])
    c.set(4, 1, TRANSPARENT)
    c.set(44, 1, TRANSPARENT)

    # Brass/iron corner awning poles (slim open sides so counter pops)
    for px in (6, 42):
        c.vline(px, 9, 14, yellow[2])
        c.vline(px + (1 if px == 6 else -1), 9, 13, yellow[4])
    # Rear subtle frame crossbar
    c.hline(7, 41, 12, cedar[2])

    # Brass push handle on left (x=1..4, y=15..19)
    c.hline(1, 4, 15, yellow[4])
    c.hline(1, 4, 18, yellow[2])
    c.vline(1, 15, 18, yellow[3])

    # Cart 3/4 tabletop (x=4..44, y=13..19 -> 6px deep horizontal counter + 1px bullnose)
    c.rect(4, 13, 44, 18, cream[6])
    c.hline(5, 43, 13, cedar[3])
    c.hline(5, 43, 14, white[6])
    c.hline(5, 43, 18, cream[4])
    c.hline(4, 44, 19, cedar[4])  # wooden front lip
    c.vline(4, 13, 28, wood[1])
    c.vline(44, 13, 28, wood[1])

    # 1) Left: Round cast-iron crepe griddle (ellipse center 12, 15.5, rx=5, ry=2.4)
    c.ellipse_fill(12.0, 15.5, 5.2, 2.5, kuro[1])
    c.ellipse_fill(12.0, 15.2, 4.4, 1.9, kuro[2])
    # Golden crepe cooking on griddle + folded triangle quarter
    c.ellipse_fill(12.0, 15.2, 3.3, 1.4, cream[5])
    c.hline(10, 14, 15, yellow[4])
    c.hline(11, 14, 16, orange[4])  # browned crepe fold
    c.set(15, 14, cedar[5])  # tiny wooden T-spreader

    # 2) Center: Two chocolate-hazelnut Nutella jars & powdered sugar shaker (x=19..27)
    for jx in (19, 23):
        c.rect(jx, 12, jx + 2, 16, darkwood[1])  # dark chocolate spread
        c.hline(jx, jx + 2, 14, white[6])        # white label
        c.set(jx + 1, 14, red[3])                # red logo dot
        c.hline(jx, jx + 2, 11, white[6])        # white lid
        c.set(jx + 2, 11, cream[4])
    # Sugar shaker
    c.rect(27, 13, 28, 16, white[5])
    c.hline(27, 28, 12, steel[5])

    # 3) Right: Churros showcase tray & paper cones packed with golden churros (x=30..42)
    # Glass/brass churro holder box
    c.rect(31, 13, 41, 17, cedar[3])
    c.rect(32, 13, 40, 16, cedar[5])
    # Crispy ridged golden churro sticks poking up at cheerful angles
    churro_cols = [orange[4], yellow[4], orange[3], yellow[5], orange[4], yellow[4]]
    for idx, cx in enumerate(range(32, 41)):
        top_y = 10 if idx % 2 == 0 else 11
        c.vline(cx, top_y, 15, churro_cols[idx % len(churro_cols)])
        if idx % 3 == 0:
            c.set(cx, top_y, white[6])  # cinnamon-sugar sparkle
    # Red-and-white paper cone front-right
    c.rect(38, 14, 41, 17, white[6])
    c.set(39, 15, red[3])
    c.set(40, 16, red[3])

    # Lower cart wooden cabinet body (x=4..44, y=20..28)
    c.rect(5, 20, 43, 27, cream[5])
    c.hline(5, 43, 20, cedar[2])  # overhang shadow under counter lip
    c.hline(5, 43, 27, cedar[3])
    c.hline(4, 44, 28, wood[1])
    # Decorative cedar vertical framing & pink/red menu signboard in center
    c.vline(5, 21, 27, cedar[4])
    c.vline(15, 21, 27, cedar[3])
    c.vline(33, 21, 27, cedar[3])
    c.vline(43, 21, 27, cedar[3])
    # Center menu plaque ("CREPE & CHURRO")
    c.rect(17, 21, 31, 26, red[3])
    c.box_outline(17, 21, 31, 26, yellow[3])
    c.hline(19, 29, 23, cream[6])
    c.hline(20, 28, 24, yellow[4])

    # Vintage spoked cart wheels (left & right)
    c.wheel(11, 26, 4, wood[1], cedar[4], yellow[4], spoke=cedar[3])
    c.wheel(37, 26, 4, wood[1], cedar[4], yellow[4], spoke=cedar[3])

    return c.save("mo2k-c06-churro-crepe-cart")


# ---------------------------------------------------------------------------
# 3. mo2k-c06-bbq-smoker-drum (2x2 = 32x32, Class A)
# Matte-black horizontal steel barrel BBQ smoker grill with chimney pipe,
# temp gauge, and fragrant smoke wisps
# ---------------------------------------------------------------------------
def draw_bbq_smoker_drum() -> Path:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    asphalt = P["asphalt"]
    orange = P["orange"]
    red = P["red"]
    yellow = P["yellow"]
    cedar = P["cedar"]
    wood = P["wood"]
    cream = P["cream"]
    coolwhite = P["coolwhite"]
    white = P["white"]

    # Ground shadow
    c.rect(4, 29, 29, 31, asphalt[0])
    c.hline(3, 28, 30, asphalt[0])
    c.set(3, 29, asphalt[1])
    c.set(29, 31, asphalt[1])

    # Fragrant pixel smoke wisps curling from chimney top-left toward top-right (binary alpha!)
    smoke_pts = [
        (7, 2, coolwhite[4]), (8, 2, white[5]),
        (9, 1, coolwhite[4]), (10, 1, white[5]), (10, 2, coolwhite[3]),
        (12, 0, coolwhite[4]), (13, 0, white[5]), (13, 1, coolwhite[4]), (14, 1, coolwhite[3]),
        (16, 0, coolwhite[3]), (17, 1, coolwhite[4]),
    ]
    for sx, sy, scol in smoke_pts:
        c.set(sx, sy, scol)

    # Left vertical chimney pipe (x=5..8, y=3..11) with elliptical open cap
    c.rect(5, 4, 8, 11, kuro[2])
    c.vline(5, 4, 11, kuro[0])
    c.vline(6, 5, 10, kuro[4])  # left pipe highlight
    c.vline(8, 4, 11, kuro[0])
    # Chimney damper cap / elliptical opening (y=3..4)
    c.hline(5, 8, 3, kuro[4])
    c.hline(6, 7, 3, kuro[5])
    c.hline(6, 7, 4, kuro[0])   # dark flue hole

    # Rear steel legs (drawn before barrel)
    c.vline(9, 22, 28, kuro[1])
    c.vline(19, 22, 28, kuro[1])

    # Lower firewood rack & split oak logs (x=8..20, y=25..27)
    c.hline(7, 21, 27, steel[2])
    c.rect(9, 25, 18, 26, wood[3])
    c.hline(9, 17, 25, wood[5])
    c.set(18, 25, cream[5])  # cut log end
    c.set(18, 26, cedar[4])
    c.set(13, 26, cream[4])

    # Right offset firebox drum (x=22..29, y=14..23)
    c.rect(22, 14, 29, 23, kuro[1])
    c.hline(23, 28, 14, kuro[0])
    c.hline(23, 28, 15, kuro[4])  # 3/4 cylindrical top highlight of firebox
    c.hline(23, 28, 16, kuro[3])
    c.hline(23, 28, 17, kuro[2])
    c.hline(23, 28, 23, kuro[0])
    c.vline(29, 15, 22, kuro[0])
    # Glowing orange coal air-damper vent on firebox front/side
    c.set(25, 19, orange[4])
    c.set(26, 19, yellow[4])
    c.set(25, 20, red[3])
    c.set(28, 18, steel[4])  # damper dial

    # Main horizontal steel smoker barrel (x=3..22, y=10..22)
    # Curved 3/4 horizontal cylinder bands (clear 5-6px top curvature!)
    c.rect(3, 10, 22, 22, kuro[2])
    c.hline(4, 21, 10, kuro[0])
    c.hline(4, 21, 11, kuro[4])  # upper cylinder catchlight
    c.hline(4, 21, 12, kuro[5])  # broad top-left cylinder highlight
    c.hline(4, 21, 13, kuro[4])
    c.hline(4, 21, 14, kuro[3])
    c.hline(4, 21, 15, kuro[2])
    c.hline(4, 21, 19, kuro[1])
    c.hline(4, 21, 20, kuro[1])
    c.hline(4, 21, 21, kuro[0])
    c.hline(4, 21, 22, kuro[0])
    # Rounded drum end-caps
    c.vline(3, 11, 21, kuro[0])
    c.vline(22, 11, 21, kuro[0])
    c.set(3, 10, TRANSPARENT)
    c.set(3, 22, TRANSPARENT)
    # Ribbed drum stiffener rings
    c.vline(6, 11, 21, kuro[3])
    c.vline(19, 11, 21, kuro[1])

    # Hinged barrel lid outline (x=7..18, y=12..18) + warm ember glow seam
    c.box_outline(7, 12, 18, 18, kuro[0])
    c.hline(8, 17, 13, kuro[5])
    c.set(9, 18, orange[4])
    c.set(10, 18, red[3])
    c.set(15, 18, orange[3])

    # Round white temperature dial gauge on lid (x=12..14, y=14..16)
    c.rect(12, 14, 14, 16, steel[4])
    c.set(13, 15, white[6])
    c.set(13, 14, red[3])  # gauge needle tip

    # Cool-touch wooden lid handle (x=11..15, y=17)
    c.hline(11, 15, 17, cedar[5])
    c.set(10, 17, steel[4])
    c.set(16, 17, steel[4])

    # Front cedar-slat prep shelf projecting in 3/4 (x=7..18, y=19..21)
    c.rect(7, 19, 18, 20, cedar[4])
    c.hline(7, 18, 19, cedar[5])
    c.hline(7, 18, 21, wood[1])
    # Red BBQ basting sauce cup & steel tongs on front shelf
    c.set(16, 19, red[3])
    c.set(17, 19, red[4])
    c.hline(9, 11, 19, steel[5])

    # Front steel legs & left iron wheel
    c.vline(7, 22, 29, kuro[2])
    c.vline(20, 22, 29, kuro[2])
    c.vline(26, 23, 29, kuro[2])
    c.set(7, 23, kuro[4])
    c.set(20, 23, kuro[4])
    c.wheel(6, 27, 3, kuro[0], steel[3], steel[5], spoke=kuro[2])

    return c.save("mo2k-c06-bbq-smoker-drum")


# ---------------------------------------------------------------------------
# 4. mo2k-c06-kebab-doner-mach (1x2 = 16x32, Class C)
# Stainless vertical rotating doner kebab broiler with golden seasoned meat cone
# and carving tray
# ---------------------------------------------------------------------------
def draw_kebab_doner_mach() -> Path:
    c = Canvas(16, 32)
    steel = P["steel"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]
    orange = P["orange"]
    red = P["red"]
    yellow = P["yellow"]
    rooftile = P["rooftile"]
    floorwood = P["floorwood"]

    # Ground contact shadow
    c.rect(2, 29, 14, 30, asphalt[0])
    c.hline(3, 13, 31, asphalt[1])

    # Top stainless motor box (x=3..12, y=2..7 -> 3px 3/4 top + 1px lip + 2px fascia)
    c.rect(3, 2, 12, 4, steel[5])
    c.hline(4, 11, 2, steel[2])
    c.hline(4, 11, 3, steel[6])
    c.hline(3, 12, 5, steel[6])  # bright front edge
    c.rect(3, 6, 12, 7, steel[3])
    c.vline(3, 2, 7, steel[1])
    c.vline(12, 2, 7, steel[1])
    c.set(5, 6, red[4])     # power rocker switch
    c.set(10, 6, steel[6])  # speed dial

    # Vertical stainless broiler housing & angled side heat shields (x=2..13, y=8..23)
    c.rect(2, 8, 13, 23, kuro[1])
    # Brushed steel side wings
    c.rect(2, 8, 3, 23, steel[4])
    c.vline(2, 8, 23, steel[1])
    c.vline(3, 8, 22, steel[5])
    c.rect(12, 8, 13, 23, steel[3])
    c.vline(13, 8, 23, steel[0])
    # Glowing infrared ceramic burners at back (visible flanking the meat cone)
    for y in range(9, 22):
        glow = yellow[4] if y % 3 == 0 else orange[4]
        c.set(4, y, glow)
        c.set(11, y, orange[3] if y % 2 == 0 else red[3])

    # Vertical steel spit rod (center x=7..8)
    c.vline(7, 7, 25, steel[5])
    c.vline(8, 7, 25, steel[3])

    # Golden seasoned rotating doner meat cone (y=9..22, wider top -> tapered base)
    # 3/4 elliptical top meat cap (y=9..11, x=5..10)
    c.hline(6, 9, 9, rooftile[5])
    c.hline(5, 10, 10, orange[4])
    c.hline(5, 10, 11, rooftile[4])
    # Re-poke spit rod center at top of meat cone
    c.set(7, 9, steel[6])
    c.set(8, 9, steel[3])
    c.set(7, 10, steel[5])

    # Layered roasted meat cone body (y=12..21)
    for y in range(12, 22):
        x0 = 5 if y <= 17 else 6
        x1 = 10 if y <= 18 else 9
        for x in range(x0, x1 + 1):
            if x == x0:
                col = orange[4] if y % 2 == 0 else rooftile[5]  # warm left light
            elif x == x1:
                col = rooftile[2] if y % 2 == 0 else floorwood[1]  # seared right shadow
            elif (x + y) % 3 == 0:
                col = rooftile[3]  # crispy charred crust fleck
            else:
                col = rooftile[4] if y % 2 == 0 else orange[3]
            c.set(x, y, col)

    # Lower 3/4 stainless octagonal catch & carving pan (x=1..14, y=22..28)
    # 5px 3/4 open pan interior (y=22..26) + 2px front stainless rim (y=27..28)
    c.rect(1, 22, 14, 26, steel[3])
    c.hline(2, 13, 22, steel[4])
    c.vline(1, 23, 28, steel[1])
    c.vline(14, 23, 28, steel[0])
    # Freshly shaved golden meat pile inside tray
    c.hline(4, 11, 24, rooftile[4])
    c.hline(3, 11, 25, orange[4])
    c.hline(5, 10, 26, rooftile[3])
    c.set(6, 24, yellow[4])
    c.set(9, 25, rooftile[2])
    # Carving knife resting on right rim
    c.hline(10, 12, 23, steel[6])
    c.hline(13, 14, 23, kuro[1])
    # Front pan lip & feet
    c.hline(2, 13, 27, steel[6])
    c.hline(2, 13, 28, steel[4])
    c.hline(1, 14, 29, steel[1])
    c.set(1, 22, TRANSPARENT)
    c.set(14, 22, TRANSPARENT)

    return c.save("mo2k-c06-kebab-doner-mach")


# ---------------------------------------------------------------------------
# 5. mo2k-c06-taco-prep-bar (3x2 = 48x32, Class A)
# Colorful Mexican street-food prep bar with stainless pans of salsa,
# guacamole, lime wedges, and warm tortillas
# ---------------------------------------------------------------------------
def draw_taco_prep_bar() -> Path:
    c = Canvas(48, 32)
    steel = P["steel"]
    glass = P["glass"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    foliage = P["foliage"]
    green = P["green"]
    pink = P["pink"]
    teal = P["teal"]
    rooftile = P["rooftile"]
    darkwood = P["darkwood"]
    wood = P["wood"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 46, 31, asphalt[0])
    c.hline(4, 45, 29, asphalt[1])

    # Main stainless prep counter 3/4 top (x=2..45, y=8..18 -> 11px deep 3/4 counter!)
    c.rect(2, 8, 45, 18, steel[4])
    c.hline(3, 44, 8, steel[2])
    c.hline(3, 44, 9, steel[5])
    c.hline(2, 45, 19, steel[6])  # crisp 1px front steel edge
    c.vline(2, 8, 29, steel[0])
    c.vline(45, 8, 29, steel[0])

    # 2x3 Grid of recessed stainless Gastronorm topping pans (x=4..32, y=10..17)
    pans = [
        # (x0, y0, x1, y1, base, hi, fleck)
        (4, 10, 12, 13, red[3], red[4], white[6]),          # Salsa Roja / Pico de Gallo
        (14, 10, 22, 13, foliage[5], foliage[6], foliage[3]),  # Fresh Avocado Guacamole
        (24, 10, 32, 13, yellow[4], yellow[5], orange[4]),  # Sweet Corn & Queso
        (4, 14, 12, 17, rooftile[3], orange[3], darkwood[1]),  # Seasoned Carne Asada / Al Pastor
        (14, 14, 22, 17, pink[3], pink[4], pink[5]),        # Pickled Pink Red Onions
        (24, 14, 32, 17, green[4], foliage[6], green[2]),   # Lime Wedges & Cilantro
    ]
    for x0, y0, x1, y1, base, hi, fleck in pans:
        c.box_outline(x0, y0, x1, y1, steel[2])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, base)
        c.set(x0 + 2, y0 + 1, hi)
        c.set(x0 + 5, y0 + 2, hi)
        c.set(x0 + 3, y0 + 2, fleck)
        c.set(x0 + 6, y0 + 1, fleck)

    # Right prep zone (x=34..43, y=10..17): White cutting board + warm corn tortilla basket
    # Tortilla cloth warmer pot at top-right (x=35..42, y=10..13)
    c.rect(35, 10, 42, 13, red[3])
    c.box_outline(35, 10, 42, 13, red[1])
    c.rect(36, 11, 41, 12, yellow[4])  # stack of warm golden corn tortillas
    c.hline(37, 40, 11, cream[6])
    # White prep board at bottom-right (x=34..43, y=14..17) with two assembled street tacos
    c.rect(34, 14, 43, 17, white[6])
    c.hline(34, 43, 17, coolwhite[3])
    # Two mini tacos on board
    c.hline(35, 37, 15, yellow[4])
    c.set(36, 15, red[4])
    c.set(37, 15, foliage[5])
    c.hline(39, 41, 15, yellow[4])
    c.set(40, 15, rooftile[3])
    c.set(41, 15, foliage[5])

    # Slim clear glass sneeze-guard upper shelf over pans (x=3..33, y=3..8)
    c.vline(4, 4, 9, steel[3])
    c.vline(32, 4, 9, steel[3])
    c.rect(4, 3, 32, 5, glass[5])
    c.hline(4, 32, 3, coolwhite[5])
    c.hline(4, 32, 6, glass[6])  # front glass edge
    # Hot sauce bottles & paper taco boats perched on top of sneeze-guard shelf!
    c.rect(7, 1, 8, 4, red[3])      # Salsa Picante bottle
    c.set(7, 0, yellow[4])
    c.rect(10, 2, 11, 4, green[3])  # Salsa Verde bottle
    c.set(10, 1, white[6])
    c.rect(15, 2, 20, 4, cream[5])  # Stack of paper taco boats
    c.hline(15, 20, 2, white[6])
    c.rect(24, 1, 27, 4, yellow[3]) # Jar of pickled jalapenos
    c.hline(24, 27, 1, steel[5])
    c.set(25, 3, foliage[4])

    # Festive Mexican Taqueria front facade (x=2..45, y=20..29)
    c.rect(3, 20, 44, 28, wood[2])
    c.hline(3, 44, 20, wood[0])  # overhang shadow under steel lip
    c.hline(3, 44, 21, steel[3])
    # Colorful Talavera / Serape geometric tile band (y=22..26)
    serape_cols = [teal[3], teal[4], yellow[4], orange[4], red[3], pink[3]]
    for x in range(3, 45):
        col_a = serape_cols[(x - 3) % len(serape_cols)]
        col_b = serape_cols[(x - 1) % len(serape_cols)]
        c.set(x, 22, cream[5])
        c.set(x, 23, col_a)
        c.set(x, 24, yellow[5] if (x % 4 == 0) else col_b)
        c.set(x, 25, col_a)
        c.set(x, 26, teal[2])
    # Lower wood & steel kickplate + caster wheels
    c.hline(3, 44, 27, wood[3])
    c.hline(2, 45, 28, wood[0])
    c.rect(5, 29, 7, 30, steel[1])
    c.rect(40, 29, 42, 30, steel[1])

    return c.save("mo2k-c06-taco-prep-bar")


# ---------------------------------------------------------------------------
# 6. mo2k-c06-hotdog-steamer (3x2 = 48x32, Class A)
# Classic yellow-and-blue umbrella street hot-dog pushcart with stainless
# bun warmer, mustard & ketchup bottles
# ---------------------------------------------------------------------------
def draw_hotdog_steamer() -> Path:
    c = Canvas(48, 32)
    yellow = P["yellow"]
    blue = P["blue"]
    red = P["red"]
    orange = P["orange"]
    green = P["green"]
    steel = P["steel"]
    glass = P["glass"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.rect(7, 30, 45, 31, asphalt[0])
    c.hline(8, 44, 29, asphalt[1])

    # Push handle on left of cart (x=3..8, y=15..19)
    c.hline(3, 8, 15, steel[5])
    c.hline(3, 8, 18, steel[2])
    c.vline(3, 15, 18, kuro[1])  # rubber grip

    # Stainless pushcart 3/4 counter deck (x=8..44, y=13..19 -> 6px 3/4 top + 1px edge)
    c.rect(8, 13, 44, 18, steel[5])
    c.hline(9, 43, 13, steel[2])
    c.hline(9, 28, 14, steel[6])
    c.hline(8, 44, 19, steel[6])  # bright front lip
    c.vline(8, 13, 28, steel[1])
    c.vline(44, 13, 28, steel[1])

    # Hot-dog boiling/steamer pan on counter center (x=16..27, y=14..18)
    c.rect(16, 14, 27, 18, steel[2])
    c.rect(17, 15, 26, 17, kuro[1])
    # Plump grilled frankfurters inside open steamer pan
    c.hline(18, 21, 15, red[4])
    c.hline(22, 25, 15, orange[4])
    c.hline(18, 21, 16, red[3])
    c.hline(22, 25, 16, red[4])
    # Flip-back stainless lid at back of pan
    c.hline(16, 27, 13, steel[6])
    c.set(21, 12, kuro[1])

    # Front-left condiment caddy: yellow mustard, red ketchup, green relish (x=10..15, y=12..17)
    c.rect(10, 14, 11, 17, yellow[4])
    c.set(10, 13, yellow[5])
    c.rect(12, 14, 13, 17, red[3])
    c.set(12, 13, red[4])
    c.rect(14, 15, 15, 17, green[4])
    c.set(14, 14, white[6])

    # Right glass-and-stainless bun & pretzel warmer cabinet (x=29..43, y=6..18)
    # 4px 3/4 stainless top cap (y=6..9) + clear glass display box (y=10..18)
    c.rect(29, 6, 43, 9, steel[5])
    c.hline(30, 42, 6, steel[2])
    c.hline(30, 42, 7, steel[6])
    c.hline(29, 43, 9, steel[4])
    c.rect(29, 10, 43, 18, glass[4])
    c.box_outline(29, 6, 43, 18, steel[1])
    c.hline(29, 43, 9, steel[5])
    # Diagonal glass highlight + two shelves of golden buns & NYC pretzel inside
    c.hline(30, 42, 14, steel[4])
    c.hline(31, 35, 12, orange[4])  # pretzel
    c.hline(37, 41, 12, cream[5])   # top buns
    c.hline(31, 35, 16, cream[5])   # lower buns
    c.hline(37, 41, 16, yellow[4])
    c.set(31, 10, coolwhite[5])
    c.set(30, 11, coolwhite[5])

    # Iconic NYC yellow-and-blue umbrella canopy on left-center (x=1..27, y=0..10)
    # Chrome umbrella pole descending onto cart at x=14
    c.vline(14, 10, 15, steel[5])
    c.vline(15, 10, 15, steel[2])
    # 3/4 Multi-panel umbrella dome (y=1..8) + scalloped flaps (y=9..10)
    c.set(14, 0, steel[5])  # finial tip
    for y in range(1, 9):
        half_w = min(13, 3 + y * 2)
        x0 = 14 - half_w
        x1 = 14 + half_w
        for x in range(x0, x1 + 1):
            # 5 alternating radial panels across x
            norm = (x - x0) / max(1, (x1 - x0))
            panel = int(norm * 5)
            is_yellow = (panel % 2 == 0)
            if is_yellow:
                col = yellow[5] if (y <= 3 and x < 16) else (yellow[4] if y <= 6 else yellow[3])
            else:
                col = blue[4] if (y <= 3 and x < 16) else (blue[3] if y <= 6 else blue[2])
            if x == x0 or x == x1 or y == 1:
                col = blue[0] if not is_yellow else yellow[1]
            c.set(x, y, col)
    # Hanging scalloped valance flaps (y=9..10)
    for x in range(1, 28):
        panel = int(((x - 1) / 26.0) * 5)
        is_yellow = (panel % 2 == 0)
        c.set(x, 9, yellow[3] if is_yellow else blue[2])
        if x % 3 != 0:
            c.set(x, 10, yellow[2] if is_yellow else blue[1])

    # Lower NYC blue-and-yellow cart body (x=8..44, y=20..28)
    c.rect(9, 20, 43, 27, blue[3])
    c.hline(9, 43, 20, blue[0])  # counter overhang shadow
    c.hline(8, 44, 28, steel[2])
    # Bold yellow NYC Hot Dogs sign banner on front (x=11..41, y=21..26)
    c.rect(11, 21, 41, 26, yellow[4])
    c.box_outline(11, 21, 41, 26, red[3])
    # Pixel hotdog emblem & text bars on banner
    c.hline(14, 20, 23, red[3])
    c.hline(14, 19, 24, blue[2])
    # Hotdog bun + sausage icon on right side of banner
    c.rect(32, 23, 38, 24, orange[4])
    c.hline(31, 39, 23, red[3])
    c.set(34, 23, yellow[5])  # mustard squiggle
    c.set(36, 23, yellow[5])

    # Large spoked pushcart wheel (center-left) & right caster wheel
    c.wheel(25, 26, 4, asphalt[0], steel[5], steel[6], spoke=steel[3])
    c.rect(11, 28, 13, 30, asphalt[0])
    c.set(12, 29, steel[4])

    return c.save("mo2k-c06-hotdog-steamer")


# ---------------------------------------------------------------------------
# 7. mo2k-c06-cotton-candy-cart (2x2 = 32x32, Class A)
# Festive red-and-gold wheeled street carnival cart with spinning pink
# cotton candy dome and popcorn kettle
# ---------------------------------------------------------------------------
def draw_cotton_candy_cart() -> Path:
    c = Canvas(32, 32)
    red = P["red"]
    yellow = P["yellow"]
    pink = P["pink"]
    steel = P["steel"]
    glass = P["glass"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    orange = P["orange"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.rect(4, 30, 29, 31, asphalt[0])
    c.hline(5, 28, 29, asphalt[1])

    # Curved brass push handle on left (x=1..4, y=15..19)
    c.hline(1, 4, 15, yellow[4])
    c.hline(1, 4, 18, yellow[2])
    c.vline(1, 15, 18, yellow[3])

    # Cart 3/4 counter deck drawn first so bowl & popcorn booth sit cleanly on top (x=4..29, y=13..17)
    c.rect(4, 13, 29, 16, cream[5])
    c.hline(5, 28, 13, cream[3])
    c.hline(5, 28, 14, cream[6])
    c.hline(4, 29, 17, yellow[4])  # gold counter front molding
    c.vline(4, 13, 17, red[1])
    c.vline(29, 13, 17, red[1])

    # Right half: Vintage red-and-gold glass popcorn popper cabinet (x=16..29, y=2..16)
    # 5px 3/4 peaked crimson-and-gold roof cap (y=2..6)
    c.rect(16, 2, 29, 6, red[3])
    c.hline(17, 28, 2, red[1])
    c.hline(17, 28, 3, red[4])
    c.hline(19, 26, 4, yellow[4])  # gold carnival marquee strip
    c.hline(16, 29, 6, yellow[4])  # gold cornice edge
    c.vline(16, 3, 6, red[1])
    c.vline(29, 3, 6, red[1])
    # Clear glass popcorn booth (y=7..15)
    c.rect(17, 7, 28, 15, glass[4])
    c.vline(16, 7, 16, yellow[3])
    c.vline(29, 7, 16, yellow[2])
    c.hline(16, 29, 16, red[2])    # popcorn cabinet base frame sitting on deck
    # Hanging stainless popping kettle inside (x=20..25, y=8..10)
    c.vline(22, 7, 8, steel[4])
    c.rect(20, 8, 25, 10, steel[5])
    c.hline(20, 25, 10, red[3])
    # Overflowing fluffy golden popcorn mountain at bottom of glass booth (y=11..15)
    for y in range(11, 16):
        for x in range(17, 29):
            if y == 11 and x in (17, 28):
                continue
            col = white[6] if (x + y) % 3 == 0 else (yellow[5] if (x + y) % 2 == 0 else cream[5])
            c.set(x, y, col)
    c.set(18, 8, coolwhite[5])
    c.set(17, 9, coolwhite[5])

    # Left half: Round stainless cotton-candy spinner bowl + clear bubble dome (x=4..15)
    # Clear protective half-bubble dome (y=6..11)
    c.ellipse_fill(10.0, 10.5, 4.8, 4.2, glass[5])
    c.ellipse_fill(10.0, 10.8, 3.8, 3.2, pink[4])  # swirling pink sugar cloud inside!
    c.set(8, 7, white[6])
    c.set(9, 7, coolwhite[5])
    c.set(9, 9, pink[5])
    c.set(11, 10, pink[5])
    # Round 3/4 stainless spinner pan sitting on counter deck (ellipse center 10.0, 13.8, rx=5.4, ry=2.4)
    c.ellipse_fill(10.0, 14.0, 5.4, 2.4, steel[2])
    c.ellipse_fill(10.0, 13.6, 4.6, 1.8, pink[4])
    c.set(10, 13, steel[5])  # central spinner head
    c.hline(6, 14, 15, steel[5])
    c.hline(7, 13, 16, steel[3])

    # Two fluffy cotton-candy cones (pink & sky-blue) standing on left holder (x=1..6, y=4..12)
    c.vline(3, 8, 12, white[6])  # left paper cone
    c.ellipse_fill(3.0, 6.2, 2.1, 2.4, pink[4])
    c.set(2, 5, pink[5])
    c.set(3, 6, pink[5])
    c.vline(6, 9, 12, white[6])  # second cone
    c.ellipse_fill(6.0, 7.5, 1.6, 1.8, glass[6])
    c.set(5, 7, white[6])

    # Festive red-and-gold carnival cabinet body (x=4..29, y=18..27)
    c.rect(4, 18, 29, 27, red[3])
    c.box_outline(4, 18, 29, 27, red[0])
    c.hline(5, 28, 18, red[1])
    # Ornate gold filigree inner frame & diamond emblem
    c.box_outline(6, 20, 27, 25, yellow[4])
    c.rect(10, 21, 15, 24, cream[6])
    c.hline(11, 14, 22, red[3])
    c.hline(11, 14, 23, yellow[4])

    # Left support leg with small caster + large golden-spoked carnival wheel on right
    c.vline(6, 27, 29, yellow[3])
    c.rect(5, 29, 7, 30, asphalt[0])
    c.wheel(21, 25, 5, red[0], yellow[4], yellow[5], spoke=yellow[3])

    return c.save("mo2k-c06-cotton-candy-cart")


# ---------------------------------------------------------------------------
# 8. mo2k-c06-shaved-ice-stall (2x2 = 32x32, Class A)
# Bright blue-awning street stall with twin swirling cherry/blue-raspberry
# slushie tanks and syrup bottles
# ---------------------------------------------------------------------------
def draw_shaved_ice_stall() -> Path:
    c = Canvas(32, 32)
    blue = P["blue"]
    coolwhite = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    green = P["green"]
    yellow = P["yellow"]
    steel = P["steel"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]

    # Ground shadow
    c.rect(3, 30, 29, 31, asphalt[0])
    c.hline(4, 28, 29, asphalt[1])

    # Rectangular 3/4 blue-and-white striped summer awning (x=2..29, y=1..8)
    # 5px 3/4 top canopy (y=1..5) + 1px front bar (y=6) + 2px wave valance (y=7..8)
    for x in range(2, 30):
        stripe = ((x - 2) // 4) % 2
        for y in range(1, 6):
            if stripe == 0:
                col = blue[4] if y <= 2 else (blue[3] if y <= 4 else blue[2])
            else:
                col = white[6] if y <= 2 else (coolwhite[5] if y <= 4 else coolwhite[4])
            c.set(x, y, col)
        c.set(x, 6, blue[2] if stripe == 0 else coolwhite[3])
        c.set(x, 7, blue[3] if stripe == 0 else coolwhite[5])
        if (x - 2) % 4 in (1, 2):
            c.set(x, 8, blue[1] if stripe == 0 else coolwhite[3])
    c.hline(3, 28, 1, blue[0])
    c.vline(2, 2, 7, blue[0])
    c.vline(29, 2, 7, blue[0])
    c.set(2, 1, TRANSPARENT)
    c.set(29, 1, TRANSPARENT)

    # Slim steel side poles
    c.vline(3, 8, 15, steel[4])
    c.vline(28, 8, 15, steel[3])

    # Stall 3/4 counter top (x=2..29, y=14..19 -> 5px deep cool-white top + 1px blue edge)
    c.rect(2, 14, 29, 18, coolwhite[5])
    c.hline(3, 28, 14, coolwhite[2])
    c.hline(3, 28, 15, white[6])
    c.hline(2, 29, 19, blue[3])
    c.vline(2, 14, 29, blue[0])
    c.vline(29, 14, 29, blue[0])

    # Twin swirling slushie machine on left-center (x=5..17, y=8..18)
    # Dispenser base & drip tray (y=15..18)
    c.rect(5, 15, 17, 17, steel[3])
    c.rect(5, 17, 17, 18, kuro[1])  # black drip tray
    # Left cylindrical tank (x=5..10, y=8..15): Cherry Red Slushie!
    c.rect(5, 8, 10, 9, blue[2])    # 3/4 elliptical blue top lid
    c.hline(6, 9, 8, blue[4])
    c.rect(5, 10, 10, 15, red[3])
    c.vline(6, 10, 14, pink[4])     # frosty swirl highlight
    c.set(8, 11, white[6])
    c.set(7, 13, red[4])
    c.set(8, 16, kuro[0])           # pull spigot
    # Right cylindrical tank (x=12..17, y=8..15): Blue-Raspberry Cyan Slushie!
    c.rect(12, 8, 17, 9, blue[2])
    c.hline(13, 16, 8, blue[4])
    c.rect(12, 10, 17, 15, glass[4])
    c.vline(13, 10, 14, glass[6])   # icy cyan swirl highlight
    c.set(15, 12, white[6])
    c.set(15, 14, blue[4])
    c.set(15, 16, kuro[0])          # pull spigot

    # Right side of counter: Colorful rainbow syrup bottles & shaved-ice bowl (x=19..27)
    # 3 glass syrup bottles (strawberry red, melon green, lemon yellow)
    c.rect(19, 12, 20, 16, red[4])
    c.set(19, 11, white[6])
    c.rect(21, 12, 22, 16, green[4])
    c.set(21, 11, white[6])
    c.rect(23, 12, 24, 16, yellow[4])
    c.set(23, 11, white[6])
    # Snowy bowl of Patbingsu / shaved ice front-right (x=24..27, y=14..17)
    c.hline(24, 27, 17, blue[4])    # bowl base
    c.rect(24, 15, 27, 16, white[6])
    c.hline(25, 26, 14, pink[4])    # strawberry drizzle & red bean top
    c.set(26, 15, red[2])

    # Refreshing summer blue front stall panel (x=3..28, y=20..29)
    c.rect(3, 20, 28, 28, blue[3])
    c.hline(3, 28, 20, blue[1])  # overhang shadow
    c.hline(2, 29, 29, blue[0])
    # Crisp white & cyan wave / ice graphic banner across front
    c.rect(5, 22, 26, 26, blue[4])
    for x in range(5, 27):
        wy = 24 if (x // 2) % 2 == 0 else 25
        c.set(x, wy, white[6])
        c.set(x, wy + 1, glass[5])
    # Mini shaved-ice cup icon on left of sign
    c.hline(8, 10, 23, pink[4])
    c.hline(8, 10, 24, white[6])

    return c.save("mo2k-c06-shaved-ice-stall")


# ---------------------------------------------------------------------------
# 9. mo2k-c06-folding-market-t (3x2 = 48x32, Class C)
# Simple folding outdoor night-market plastic table with beer cups,
# skewers, and portable lantern
# ---------------------------------------------------------------------------
def draw_folding_market_t() -> Path:
    c = Canvas(48, 32)
    coolwhite = P["coolwhite"]
    white = P["white"]
    cream = P["cream"]
    steel = P["steel"]
    kuro = P["kuro"]
    asphalt = P["asphalt"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    green = P["green"]
    blue = P["blue"]
    rooftile = P["rooftile"]

    # Ground contact shadow plane connecting rear (y=26) and front (y=29) legs
    c.rect(7, 27, 42, 30, asphalt[0])
    c.hline(9, 40, 26, asphalt[1])
    c.hline(8, 41, 30, asphalt[1])

    # Open tubular steel folding legs (Class C depth offset!)
    # Rear legs (darker, shorter: terminate at y=26)
    for rx in (10, 37):
        c.vline(rx, 19, 26, steel[1])
        c.vline(rx + 1, 19, 26, steel[2])
    # Diagonal folding wishbone cross-braces under tabletop
    for i in range(5):
        c.set(8 + i, 23 - (i // 2), steel[2])
        c.set(39 - i, 23 - (i // 2), steel[2])
    c.hline(12, 36, 20, steel[2])  # under-frame steel rail

    # Front legs (brighter, lower: extend down to y=29)
    for fx in (6, 40):
        c.vline(fx, 19, 29, steel[1])
        c.vline(fx + 1, 19, 29, steel[4])
        c.set(fx + 1, 29, kuro[0])  # rubber foot cap

    # Blow-molded folding plastic 3/4 tabletop (x=4..43, y=9..18)
    # 9px 3/4 rectangular top plane (y=9..17) + slim 2px molded plastic front lip (y=18..19)
    c.rect(4, 9, 43, 17, coolwhite[5])
    c.hline(5, 42, 9, coolwhite[2])
    c.hline(5, 42, 10, white[6])
    # Subtle center folding seam at x=23..24
    c.vline(23, 10, 17, coolwhite[3])
    c.vline(24, 10, 17, white[6])
    # Slim 2px molded front edge (Class C thin slab, NOT thick wooden block)
    c.hline(4, 43, 18, coolwhite[3])
    c.hline(4, 43, 19, coolwhite[1])
    c.vline(4, 10, 18, coolwhite[1])
    c.vline(43, 10, 18, coolwhite[1])
    c.set(4, 9, TRANSPARENT)
    c.set(43, 9, TRANSPARENT)

    # Warm ambient lantern light pool on left-center tabletop!
    c.ellipse_fill(11.0, 12.5, 5.0, 2.2, cream[6])

    # 1) Left-back: Glowing portable night-market lantern (x=8..13, y=3..12)
    c.hline(9, 12, 3, steel[3])       # wire bail handle
    c.hline(8, 13, 5, kuro[1])        # lantern hood rim
    c.hline(9, 12, 4, kuro[3])
    c.rect(9, 6, 12, 10, orange[4])   # glowing amber globe
    c.rect(10, 6, 11, 9, yellow[5])   # bright warm LED core
    c.set(9, 7, yellow[4])
    c.rect(8, 11, 13, 12, kuro[1])    # lantern base
    c.hline(9, 12, 11, kuro[3])
    c.hline(9, 13, 13, coolwhite[3])  # contact shadow on table

    # 2) Center: Stainless/foil platter of sizzling BBQ meat skewers + chili dip (x=16..28, y=11..16)
    c.hline(17, 28, 17, coolwhite[3]) # platter shadow on table
    c.rect(16, 11, 27, 16, steel[4])
    c.box_outline(16, 11, 27, 16, steel[1])
    c.rect(17, 12, 26, 15, cream[5])  # parchment liner
    # 3 grilled yakitori/lamb skewers with meat & green scallion bits
    for sy in (12, 14, 15):
        c.set(15, sy, cream[3])  # bamboo skewer stick ends poking left
        c.set(18, sy, rooftile[3])
        c.set(19, sy, orange[4])
        c.set(20, sy, green[3])
        c.set(21, sy, rooftile[4])
        c.set(22, sy, rooftile[2])
    # Small red chili sauce dish inside platter
    c.rect(24, 12, 25, 13, white[6])
    c.set(24, 12, red[3])

    # Blue tissue / napkin box at back-center (x=25..29, y=8..11)
    c.rect(25, 9, 29, 11, blue[3])
    c.hline(26, 28, 8, white[6])  # popped white tissue

    # 3) Right: Three frosty draft beer cups with snowy foam heads (x=31..40, y=7..15)
    beer_cups = [(31, 8), (36, 7), (34, 11)]
    for bx, by in beer_cups:
        c.hline(bx, bx + 2, by, white[6])          # frothy white foam top
        c.rect(bx, by + 1, bx + 2, by + 3, yellow[4])  # golden lager
        c.vline(bx, by + 1, by + 3, yellow[5])     # left highlight
        c.vline(bx + 2, by + 1, by + 3, orange[3]) # amber right shade
        c.hline(bx, bx + 2, by + 4, coolwhite[3])  # cup shadow on table

    return c.save("mo2k-c06-folding-market-t")


# ---------------------------------------------------------------------------
# 10. mo2k-c06-propane-tank-pair (1x2 = 16x32, Class A)
# Pair of weathered grey-and-red commercial steel LPG propane tanks
# with brass valve regulators
# ---------------------------------------------------------------------------
def draw_propane_tank_pair() -> Path:
    c = Canvas(16, 32)
    steel = P["steel"]
    ibushi = P["ibushi"]
    stone = P["stone"]
    red = P["red"]
    yellow = P["yellow"]
    orange = P["orange"]
    white = P["white"]
    asphalt = P["asphalt"]

    # Ground shadow for staggered cylinder pair
    c.rect(2, 27, 14, 30, asphalt[0])
    c.hline(7, 14, 30, asphalt[0])
    c.hline(8, 13, 31, asphalt[1])

    def draw_tank(x0: int, y_top: int, y_bot: int, is_front: bool) -> None:
        # Width = 8px (x0 .. x0+7)
        # 1) Top cylindrical valve guard collar (x0+1 .. x0+6, y_top .. y_top+3)
        c.rect(x0 + 1, y_top, x0 + 6, y_top + 3, steel[2])
        c.hline(x0 + 2, x0 + 5, y_top, steel[5])       # top elliptical rim highlight
        c.vline(x0 + 1, y_top + 1, y_top + 3, steel[1])
        c.vline(x0 + 6, y_top + 1, y_top + 3, steel[0])
        # Cutout window in collar showing gleaming brass regulator valve
        c.rect(x0 + 3, y_top + 1, x0 + 4, y_top + 3, yellow[4])
        c.set(x0 + 3, y_top + 1, yellow[5])
        if is_front:
            c.set(x0 + 5, y_top + 2, white[6])  # tiny pressure gauge dial

        # 2) 3/4 Elliptical upper tank dome shoulder (y_top+4 .. y_top+6 -> rounded 3/4 dome!)
        c.hline(x0 + 2, x0 + 5, y_top + 4, steel[5])
        c.hline(x0 + 1, x0 + 6, y_top + 5, steel[4])
        c.set(x0 + 1, y_top + 5, steel[2])
        c.set(x0 + 6, y_top + 5, steel[1])
        c.set(x0 + 2, y_top + 4, steel[6])  # bright top-left dome catchlight
        c.set(x0 + 2, y_top + 5, steel[6])

        # 3) Cylindrical vertical tank body (y_top+6 .. y_bot-2)
        for y in range(y_top + 6, y_bot - 1):
            # Red commercial LPG hazard shoulder band (4px curved wrap!)
            in_red_band = (y_top + 7 <= y <= y_top + 10)
            for dx in range(8):
                x = x0 + dx
                if dx == 0:
                    col = red[0] if in_red_band else steel[1]
                elif dx == 7:
                    col = red[0] if in_red_band else steel[0]
                elif dx in (1, 2):
                    col = (red[4] if dx == 2 else red[3]) if in_red_band else (steel[5] if dx == 2 else steel[4])
                elif dx in (3, 4):
                    col = red[3] if in_red_band else ibushi[4]
                elif dx == 5:
                    col = red[2] if in_red_band else steel[3]
                else:  # dx == 6
                    col = red[1] if in_red_band else steel[2]
                c.set(x, y, col)

        # Curved 1px dip on red band top/bottom center to reinforce 3/4 cylinder wrap!
        c.hline(x0 + 2, x0 + 5, y_top + 7, steel[4])
        c.set(x0 + 2, y_top + 7, steel[5])
        c.hline(x0 + 2, x0 + 5, y_top + 11, red[3])
        c.set(x0 + 2, y_top + 11, red[4])
        c.set(x0 + 5, y_top + 11, red[2])

        # White stencil mark on red LPG band + center horizontal weld ring + weathered scuffs
        c.set(x0 + 3, y_top + 9, white[6])
        c.set(x0 + 5, y_top + 9, white[5])
        weld_y = (y_top + 12 + y_bot - 2) // 2
        c.hline(x0 + 1, x0 + 6, weld_y, steel[2])
        c.set(x0 + 2, weld_y, steel[4])
        # Subtle weathered rust/scuff pixels
        c.set(x0 + 4, weld_y + 2, stone[2])
        c.set(x0 + 3, weld_y + 3, stone[3])

        # 4) Curved elliptical bottom base & foot ring (y_bot-1 .. y_bot)
        c.hline(x0 + 1, x0 + 6, y_bot - 1, steel[2])
        c.set(x0 + 2, y_bot - 1, steel[3])
        c.hline(x0 + 2, x0 + 5, y_bot, steel[0])
        c.set(x0 + 1, y_bot - 1, steel[0])
        c.set(x0 + 6, y_bot - 1, steel[0])

    # Draw rear-left tank (x=1..8, y=3..26) then front-right tank (x=7..14, y=5..28)
    draw_tank(1, 3, 26, is_front=False)
    draw_tank(7, 5, 28, is_front=True)

    # Twin-tank orange high-pressure LPG manifold pigtail hose linking both valves
    c.set(6, 5, orange[4])
    c.set(7, 6, orange[4])
    c.set(8, 7, orange[3])
    c.set(9, 7, yellow[4])

    return c.save("mo2k-c06-propane-tank-pair")


def build_preview_4x(paths: list[Path]) -> None:
    scale = 4
    pad = 12
    cols = 4
    imgs = [(p.stem, Image.open(p)) for p in paths]
    cell_w = max(im.width for _, im in imgs) * scale + 24
    cell_h = max(im.height for _, im in imgs) * scale + 32
    rows = math.ceil(len(imgs) / cols)
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + pad * 2), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (name, im) in enumerate(imgs):
        gx = idx % cols
        gy = idx // cols
        ox = pad + gx * cell_w
        oy = pad + gy * cell_h
        draw.rectangle([ox + 2, oy + 2, ox + cell_w - 4, oy + cell_h - 4], fill=(48, 46, 64, 255), outline=(88, 84, 108, 255))
        up = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        ix = ox + (cell_w - up.width) // 2
        iy = oy + 8 + (cell_h - 28 - up.height) // 2
        # Checkerboard behind sprite
        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (62, 60, 78, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (52, 50, 68, 255)
                draw.rectangle([ix + cx, iy + cy, min(ix + cx + 7, ix + up.width - 1), min(iy + cy + 7, iy + up.height - 1)], fill=chk)
        sheet.alpha_composite(up, (ix, iy))
        short_label = name.replace("mo2k-c06-", "") + f" ({im.width}x{im.height})"
        draw.text((ox + 6, oy + cell_h - 18), short_label, fill=(235, 232, 224, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    paths = [
        draw_foodtruck_counter(),
        draw_churro_crepe_cart(),
        draw_bbq_smoker_drum(),
        draw_kebab_doner_mach(),
        draw_taco_prep_bar(),
        draw_hotdog_steamer(),
        draw_cotton_candy_cart(),
        draw_shaved_ice_stall(),
        draw_folding_market_t(),
        draw_propane_tank_pair(),
    ]
    build_preview_4x(paths)
    print(f"Generated {len(paths)} pieces and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
