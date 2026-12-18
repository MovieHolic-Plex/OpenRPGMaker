#!/usr/bin/env python3
"""
J10 Akihabara, Otaku, Retro Game Shop, Gachapon & Maid Cafe
(j10_akihabara_otaku_maid) — Final Batch j10_b10
아키하바라·오타쿠·메이드카페 마이크로소품 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- Zero baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class C micro-vignettes, 32x16px)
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}

ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def box(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j10-famicom-cart-set (32x16, 2x1, C)
# Two colorful vintage pixel game cartridges and a classic red-gold corded gamepad.
# ---------------------------------------------------------------------------
def gen_famicom_cart_set() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    y2, y3, y4, y5 = P["yellow"][2:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    mp1, mp2, mp3, mp4 = P["maple"][1:5]
    o4, o5 = P["orange"][4], P["orange"][5]
    cr4, cr5, cr6 = P["cream"][4:7]
    w5, w6 = P["white"][5], P["white"][6]
    tl4, tl5 = P["teal"][4], P["teal"][5]

    # Contact shadows (two staggered Famicom cartridges + corded gamepad)
    c.rect(3, 4, 11, 11, sh)
    c.rect(7, 7, 16, 14, sh)
    c.rect(18, 8, 31, 14, sh)

    # --- 1. Back-Left: Sunny-Yellow Vintage Famicom Cartridge (x=2..10, y=2..10) ---
    c.rect(2, 2, 10, 10, y2)
    c.rect(2, 2, 9, 9, y4)
    c.hline(2, 9, 2, y5)          # top edge highlight
    c.vline(2, 2, 8, y5)          # left edge highlight
    c.hline(3, 8, 3, y3)          # molded top grip rib groove
    # Illustrated RPG label sticker (x=3..8, y=4..7)
    c.rect(3, 4, 8, 7, bl3)
    c.hline(3, 8, 4, bl5)
    c.set(4, 5, w6)               # tiny pixel sword/star emblem on cart label
    c.set(5, 6, tl5)
    c.set(7, 5, rd5)
    # 3/4 bottom pin-connector lip (y=8..9)
    c.hline(3, 8, 9, y3)

    # --- 2. Front-Center: Electric Cobalt-Blue Famicom Cartridge (x=6..15, y=5..13) ---
    c.rect(6, 5, 15, 13, bl1)
    c.rect(6, 5, 14, 12, bl4)
    c.hline(6, 14, 5, bl5)        # crisp top bevel
    c.vline(6, 5, 11, bl5)        # left highlight
    c.hline(7, 13, 6, bl2)        # Famicom top finger-grip groove
    # Vibrant fiery action-game sticker label (x=7..13, y=7..10)
    c.rect(7, 7, 13, 10, rd3)
    c.hline(7, 12, 7, o5)
    c.set(8, 8, y5)               # pixel explosion / title logo
    c.set(9, 8, w6)
    c.set(10, 9, y4)
    c.set(12, 8, o4)
    # Recessed lower cartridge skirt & 60-pin slot lip (x=7..14, y=11..13)
    c.hline(6, 14, 11, bl3)
    c.hline(7, 13, 12, bl2)
    c.hline(8, 12, 13, kr1)       # dark edge connector recess

    # --- 3. Right: Classic Maroon-Red & Brushed-Gold Corded Famicom Gamepad (x=17..30, y=2..13) ---
    # Snaking dark rubber controller cord looping from top center (x=20..25, y=2..6)
    kr4 = P["kuro"][4]
    c.set(23, 5, kr3)
    c.set(22, 4, kr4)
    c.set(21, 3, kr4)
    c.set(22, 2, kr4)
    c.set(23, 2, kr3)
    c.set(24, 2, kr4)
    c.set(25, 3, kr3)
    c.set(25, 4, kr2)

    # Maroon-red outer rectangular controller body (x=17..30, y=6..13)
    c.rect(17, 6, 30, 13, mp1)    # 3/4 dark maroon lower rim at y=13 & x=30
    c.rect(17, 6, 29, 12, mp3)
    c.hline(17, 29, 6, rd4)       # top-lit crimson bezel edge
    c.vline(17, 6, 11, rd4)       # left-lit bezel edge
    # Brushed metallic gold faceplate inset (x=18..28, y=7..11)
    c.rect(18, 7, 28, 11, cr5)
    c.hline(18, 27, 7, cr6)
    c.hline(18, 28, 11, y3)       # lower metallic gold sheen
    # Iconic black cross D-Pad on left (x=19..21, y=8..10)
    c.hline(19, 21, 9, kr1)
    c.vline(20, 8, 10, kr1)
    c.set(20, 8, kr2)
    # Tiny dark SELECT / START rubber bars in lower center (x=23..24, y=10)
    c.set(23, 10, kr2)
    c.set(24, 10, kr2)
    # Two bright crimson-red round B / A action buttons on right (x=26, 28, y=9)
    c.set(26, 9, rd4)
    c.set(26, 8, rd5)
    c.set(28, 9, rd4)
    c.set(28, 8, rd5)

    c.save("jp-j10-famicom-cart-set")


# ---------------------------------------------------------------------------
# 2. jp-j10-gacha-capsules-p (32x16, 2x1, C)
# Scattered red, blue and yellow plastic gachapon capsules with a tiny opened chibi robot toy.
# ---------------------------------------------------------------------------
def gen_gacha_capsules_p() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    y2, y3, y4, y5 = P["yellow"][2:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    tl4, tl5 = P["teal"][4], P["teal"][5]

    # Contact shadows (red capsule, yellow capsule, open blue shell, chibi mecha, clear dome)
    c.ellipse(4.8, 8.2, 3.2, 1.5, sh)
    c.ellipse(7.8, 13.2, 3.4, 1.5, sh)
    c.ellipse(13.8, 13.0, 3.2, 1.4, sh)
    c.ellipse(20.5, 12.8, 3.8, 1.6, sh)
    c.ellipse(27.5, 12.8, 3.0, 1.4, sh)

    # --- 1. Top-Left: Closed Crimson-Red & Clear Gachapon Capsule Ball (x=2..7, y=2..7) ---
    # Upper clear plastic dome (y=2..4) with prize silhouette & specular glint
    c.hline(3, 6, 2, gl6)
    c.rect(2, 3, 7, 4, gl5)
    c.set(3, 3, w6)               # crisp plastic dome highlight
    c.set(5, 4, y4)               # tiny prize peeking inside clear dome
    # Lower crimson-red plastic hemisphere (y=5..7)
    c.rect(2, 5, 7, 6, rd4)
    c.set(2, 5, rd5)
    c.set(3, 5, rd5)
    c.vline(7, 5, 6, rd2)
    c.hline(3, 6, 7, rd2)

    # --- 2. Bottom-Left: Closed Sunny-Yellow & Clear Gachapon Capsule Ball (x=5..10, y=7..12) ---
    c.hline(6, 9, 7, gl6)
    c.rect(5, 8, 10, 9, gl5)
    c.set(6, 8, w6)
    c.set(8, 9, bl4)              # blue prize visible inside
    c.rect(5, 10, 10, 11, y4)
    c.set(5, 10, y5)
    c.set(6, 10, y5)
    c.vline(10, 10, 11, y2)
    c.hline(6, 9, 12, y3)

    # --- 3. Center: Popped-Open Cobalt-Blue Capsule Half-Shell & Mini Checklist Slip (x=11..16, y=4..13) ---
    # Tiny folded white gacha mini-booklet insert strip above shell (x=11..14, y=4..6)
    c.rect(11, 4, 14, 6, cw3)
    c.rect(11, 4, 13, 5, w6)
    c.set(12, 5, rd4)
    c.set(13, 5, bl4)
    # Cup-up opened blue plastic bottom hemisphere (x=11..16, y=9..13)
    c.rect(11, 10, 16, 12, bl4)
    c.hline(12, 15, 13, bl2)
    c.vline(16, 10, 12, bl2)
    c.hline(11, 16, 9, bl5)       # circular snap-rim top oval
    c.hline(12, 15, 10, bl1)      # hollow dark bowl interior!
    c.set(11, 10, bl5)

    # --- 4. Center-Right Hero: Tiny Opened Chibi Mecha Robot Toy! (x=17..24, y=2..12) ---
    # Dark grey miniature collector display base disk (x=18..23, y=11..12)
    c.hline(18, 23, 12, kr1)
    c.hline(18, 23, 11, kr2)
    # Golden V-fin antenna crest on forehead (x=19..22, y=2..3)
    c.set(18, 2, y5)
    c.set(19, 3, y5)
    c.set(22, 3, y5)
    c.set(23, 2, y5)
    c.hline(20, 21, 3, rd5)       # red forehead gem
    # Oversized Chibi White Mecha Helmet Head (x=18..23, y=4..6)
    c.rect(18, 4, 23, 6, w6)
    c.vline(23, 4, 6, cw3)
    # Glowing emerald-cyan mecha eyes in dark visor slit (y=5)
    c.hline(19, 22, 5, kr1)
    c.set(19, 5, tl5)
    c.set(22, 5, tl5)
    # Heroic Blue & Yellow Mecha Torso + Tiny White Arms & Red Shield (x=17..24, y=7..9)
    c.rect(19, 7, 22, 9, bl4)
    c.set(19, 7, bl5)
    c.set(20, 8, y5)              # yellow chest vent L
    c.set(21, 8, y5)              # yellow chest vent R
    c.vline(18, 7, 8, w6)         # left chibi robot arm
    c.vline(17, 7, 9, tl5)        # tiny glowing cyan beam saber held in hand!
    c.set(17, 6, w6)
    c.vline(23, 7, 8, cw4)        # right chibi robot arm
    c.vline(24, 7, 9, rd4)        # tiny crimson mecha shield on right arm!
    c.set(24, 7, rd5)
    # Tiny Red Chibi Mecha Feet (y=10..11)
    c.set(19, 10, rd5)
    c.set(20, 10, w5)
    c.set(21, 10, cw3)
    c.set(22, 10, rd4)

    # --- 5. Far-Right: Matching Popped-Off Clear Plastic Top Dome Shell (x=25..30, y=8..12) ---
    c.hline(26, 29, 8, gl6)
    c.rect(25, 9, 30, 11, gl4)
    c.rect(26, 9, 28, 10, gl5)
    c.set(26, 9, w6)              # glossy clear plastic highlight
    c.hline(25, 30, 12, gl6)      # translucent snap-ring lip resting on table
    c.set(30, 11, gl3)

    c.save("jp-j10-gacha-capsules-p")


# ---------------------------------------------------------------------------
# 3. jp-j10-omurice-parfait (32x16, 2x1, C)
# Maid-cafe plate of golden omurice with red ketchup heart beside a tall pink strawberry cream parfait.
# ---------------------------------------------------------------------------
def gen_omurice_parfait() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    y3, y4, y5 = P["yellow"][3:6]
    o3, o4, o5 = P["orange"][3:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    pk2, pk3, pk4, pk5 = P["pink"][2:6]
    gr4, gr5 = P["green"][4], P["green"][5]
    gl4, gl5, gl6 = P["glass"][4:7]
    st4, st5, st6 = P["steel"][4:7]
    cd5, cd6 = P["cedar"][5], P["cedar"][6]

    # Contact shadows (oval omurice plate + spoon + tall parfait goblet base)
    c.ellipse(10.0, 11.4, 8.2, 3.2, sh)
    c.ellipse(25.5, 13.4, 3.8, 1.4, sh)

    # --- 1. Left: Maid-Cafe White Porcelain Plate with Ketchup-Heart Omurice (x=1..18, y=4..13) ---
    # 3/4 oval white porcelain plate with soft blue-grey under-rim & inner well
    c.ellipse(9.5, 9.5, 8.0, 3.8, cw2)
    c.ellipse(9.5, 8.9, 8.0, 3.6, w6)
    c.ellipse(9.5, 9.0, 6.4, 2.7, cw4)

    # Plump Football-Shaped Golden Egg Omurice Mound on plate (x=4..15, y=4..11)
    c.ellipse(9.5, 8.0, 5.8, 3.1, o4)
    c.ellipse(9.3, 7.7, 5.4, 2.8, y4)
    c.ellipse(8.8, 7.1, 4.4, 2.2, y5)
    c.hline(7, 11, 5, y5)         # plump golden egg cushion framing top of ketchup heart!
    c.set(6, 5, w6)               # glossy fluffy egg highlight
    c.set(5, 6, w6)
    # Tiny fresh green parsley garnish sprig on left end of omurice
    c.set(4, 8, gr5)
    c.set(5, 9, gr4)

    # Iconic Maid-Cafe Hand-Drawn Red Ketchup Heart ('Moe Moe Kyun!') in center (x=7..11, y=6..9)
    c.set(7, 6, rd5)
    c.set(8, 6, rd4)
    c.set(10, 6, rd5)
    c.set(11, 6, rd4)
    c.hline(7, 11, 7, rd4)
    c.set(8, 7, rd5)
    c.hline(8, 10, 8, rd3)
    c.set(9, 9, rd3)

    # Tiny silver spoon resting along lower-right edge of plate (x=14..18, y=11..13)
    c.rect(14, 11, 15, 12, st6)   # spoon bowl
    c.set(14, 11, w6)
    c.line(16, 12, 18, 13, st5)   # spoon handle

    # --- 2. Right: Tall Pink Strawberry Cream Maid-Cafe Parfait (x=21..30, y=1..14) ---
    # Clear fluted glass pedestal foot & stem (x=22..28, y=11..14)
    c.hline(23, 27, 14, gl5)
    c.hline(22, 28, 13, gl6)
    c.set(23, 13, w6)
    c.rect(24, 11, 26, 12, gl5)
    c.set(24, 11, gl6)

    # Flared Parfait Glass Goblet Cup showing layered pink mousse, cream & berry syrup (x=21..29, y=5..10)
    # Bottom ruby strawberry syrup layer (y=9..10)
    c.hline(23, 27, 10, rd3)
    c.hline(22, 28, 9, rd4)
    # Middle whipped white cream & pastel-pink strawberry ice-cream layers (y=6..8)
    c.hline(22, 28, 8, w6)
    c.hline(21, 29, 7, pk4)
    c.hline(21, 29, 6, pk5)
    # Fluted glass rim & specular glass reflection down left side
    c.vline(21, 5, 8, gl6)
    c.vline(29, 5, 8, gl4)
    c.set(22, 9, gl6)

    # Fluffy Whipped Cream Crown, Whole Red Strawberry & Biscuit Wafer Stick on Top (y=1..5)
    c.hline(21, 29, 5, w6)        # ruffled whipped cream collar overhanging rim
    c.set(28, 5, cw4)
    c.hline(22, 27, 4, w6)
    c.set(27, 4, pk5)             # pink strawberry scoop peeking beside cream
    c.set(28, 4, pk4)
    c.hline(23, 26, 3, w6)
    # Crispy rolled wafer stick poking out top-right at an angle (x=27..29, y=1..3)
    c.set(29, 1, cd6)
    c.set(28, 2, cd6)
    c.set(27, 3, cd5)
    # Bright red whole strawberry with tiny green leaf crown perched at top apex (x=24..25, y=1..2)!
    c.set(24, 1, gr5)             # strawberry leaf calyx
    c.set(25, 1, rd5)
    c.set(24, 2, rd5)
    c.set(25, 2, rd4)

    c.save("jp-j10-omurice-parfait")


# ---------------------------------------------------------------------------
# 4. jp-j10-penlights-towel (32x16, 2x1, C)
# Three glowing neon pink, cyan and yellow concert glowstick penlights beside a folded idol live towel.
# ---------------------------------------------------------------------------
def gen_penlights_towel() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    st4, st5, st6 = P["steel"][4:7]
    pk2, pk3, pk4, pk5 = P["pink"][2:6]
    rd3, rd4, rd5 = P["red"][3:6]
    tl3, tl4, tl5 = P["teal"][3:6]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    y3, y4, y5 = P["yellow"][3:6]
    o4 = P["orange"][4]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    bl4, bl5 = P["blue"][4], P["blue"][5]

    # Contact shadows (three concert penlights + folded idol slogan towel)
    c.ellipse(8.0, 12.6, 6.8, 1.8, sh)
    c.rect(17, 6, 31, 14, sh)

    # --- 1. Left Trio: Three Glowing Idol Concert LED Penlights ('King Blades', x=1..14, y=1..13) ---
    # Penlight A (Left, slightly angled left, Neon Sakura-Pink: x=2..4, y=2..13)
    # Glowing neon pink wand tube (y=2..8)
    c.rect(2, 2, 4, 8, pk4)
    c.vline(3, 2, 8, w6)          # bright white LED core!
    c.vline(2, 2, 8, pk5)         # soft neon pink left glow
    c.set(3, 2, pk5)
    # Silver collar & white ergonomic grip handle (y=9..13)
    c.hline(2, 4, 9, st6)
    c.rect(2, 10, 4, 12, w5)
    c.vline(2, 10, 12, w6)
    c.set(3, 11, rd4)             # color-switch button
    c.set(2, 13, pk4)             # wrist strap loop hint

    # Penlight B (Center, tall upright, Electric Aqua-Cyan: x=7..9, y=1..13)
    # Glowing electric cyan wand tube (y=1..8)
    c.rect(7, 1, 9, 8, tl4)
    c.vline(8, 1, 8, w6)          # bright white LED core!
    c.vline(7, 1, 8, tl5)         # aqua glow edge
    c.set(8, 1, gl6)
    # Silver collar & white grip handle (y=9..13)
    c.hline(7, 9, 9, st6)
    c.rect(7, 10, 9, 12, w5)
    c.vline(7, 10, 12, w6)
    c.set(8, 11, tl4)             # power button
    c.set(8, 13, gl6)             # wrist strap loop

    # Penlight C (Right, slightly shorter/staggered, Vivid Sunny-Yellow: x=12..14, y=2..13)
    # Glowing neon yellow wand tube (y=2..8)
    c.rect(12, 2, 14, 8, o4)
    c.vline(13, 2, 8, w6)         # bright white LED core!
    c.vline(12, 2, 8, y5)         # sunny yellow glow edge
    c.vline(14, 2, 8, y4)
    c.set(13, 2, y5)
    # Silver collar & white grip handle (y=9..13)
    c.hline(12, 14, 9, st6)
    c.rect(12, 10, 14, 12, w5)
    c.vline(12, 10, 12, w6)
    c.set(13, 11, o4)
    c.set(14, 13, y5)

    # --- 2. Right: Folded Idol Live Concert Slogan Muffler Towel (x=16..30, y=4..13) ---
    # 3/4 thick folded concert towel stack: vibrant deep navy body with hot-pink borders & bold yellow/white idol logo!
    c.rect(16, 4, 30, 13, nv1)
    # Top face of folded towel (x=16..29, y=4..10)
    c.rect(16, 4, 29, 10, nv3)
    c.vline(29, 4, 10, nv2)
    # Hot-pink woven concert border stripes along top and bottom of top face (y=4, y=10)
    c.hline(16, 28, 4, pk5)
    c.set(29, 4, pk4)
    c.hline(16, 28, 10, pk4)
    c.set(29, 10, pk3)
    # Bold pixel idol live slogan lettering & star motif across center of towel (x=18..27, y=6..8)!
    # Left golden star emblem (x=18..19, y=6..8)
    c.set(18, 7, y5)
    c.set(19, 6, y5)
    c.set(19, 7, w6)
    c.set(19, 8, y4)
    c.set(20, 7, y5)
    # Crisp white/cyan bold slogan characters across banner (x=22..27, y=6..8)
    c.vline(22, 6, 8, w6)
    c.set(23, 8, w6)
    c.vline(25, 6, 8, w6)
    c.set(25, 6, tl5)
    c.vline(27, 6, 8, pk5)
    c.set(27, 6, w6)
    # Fluffy 3/4 U-folded terrycloth front thickness layers (y=11..13)
    c.hline(16, 29, 11, nv4)      # upper folded fabric lip
    c.hline(17, 29, 12, nv1)      # dark fold crease recess
    c.hline(16, 29, 13, pk3)      # bottom pink towel hem layer peeking underneath!

    c.save("jp-j10-penlights-towel")


# ---------------------------------------------------------------------------
# 5. jp-j10-ita-bag-badges (32x16, 2x1, C)
# Pastel tote bag with clear front window packed with shiny character tin badges and mascot charm.
# ---------------------------------------------------------------------------
def gen_ita_bag_badges() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    pk1, pk2, pk3, pk4, pk5 = P["pink"][1:6]
    rd3, rd4, rd5 = P["red"][3:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    bl3, bl4, bl5 = P["blue"][3:6]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    o4, o5 = P["orange"][4], P["orange"][5]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    kr1 = P["kuro"][1]

    # Contact shadows (structured pastel ita-bag + dangling plush mascot charm)
    c.rect(4, 6, 23, 14, sh)
    c.ellipse(27.2, 13.0, 3.0, 1.4, sh)

    # --- 1. Twin Arched Pastel Tote Shoulder Handles at Top (x=8..17, y=1..4) ---
    c.hline(10, 15, 1, pk5)
    c.set(9, 2, pk5)
    c.set(16, 2, pk4)
    c.vline(8, 3, 4, pk5)
    c.vline(17, 3, 4, pk3)
    # Inner rear handle arch hint for 3/4 depth
    c.hline(11, 14, 2, pk3)
    c.set(10, 3, pk3)
    c.set(15, 3, pk2)

    # --- 2. Structured Pastel-Pink 3/4 Tote Bag Body (x=3..22, y=4..13) ---
    c.rect(3, 4, 22, 13, pk2)
    # 3/4 top zippered gusset plane (x=3..21, y=4..5)
    c.hline(3, 21, 4, pk5)
    c.hline(4, 21, 5, cr6)        # cream zipper track & ruffle trim along top!
    c.set(12, 4, y5)              # tiny gold zipper pull tab
    # Pastel-pink structured bag front & side framing borders
    c.rect(3, 6, 21, 12, pk4)
    c.vline(3, 4, 12, pk5)        # bright left faux-leather edge
    c.vline(22, 5, 12, pk2)       # shaded 3/4 right side gusset
    c.hline(4, 21, 13, pk1)       # dark bottom seam

    # Cute crimson satin ribbon bow pinned at top-left corner of bag (x=3..6, y=5..7)
    c.set(3, 5, rd5)
    c.set(5, 5, rd5)
    c.set(4, 6, w6)               # pearl center knot of ribbon bow
    c.set(3, 7, rd4)
    c.set(5, 7, rd4)

    # --- 3. Clear PVC Front Display Window Packed with 8 Shiny 2x2 Tin Badges! (x=5..19, y=6..11) ---
    # Recessed dark quilted oshi-insert backing inside clear vinyl window so all 8 badges separate cleanly!
    gl2 = P["glass"][2]
    c.rect(5, 6, 19, 11, gl2)
    c.hline(5, 19, 8, gl3)        # 1px horizontal quilted backing gap between upper & lower badge rows!

    # 2 rows x 4 cols of crisp 2x2 shiny round character can-badges (with top-left specular glints!)
    # Row 1 (y=6..7): x=6..7 (Red), x=9..10 (Blue), x=12..13 (Yellow), x=15..16 (Teal)
    badges_top = [
        (6, rd5, rd4),
        (9, bl5, bl4),
        (12, y5, y4),
        (15, tl5, tl4),
    ]
    for bx, c_hi, c_lo in badges_top:
        c.set(bx, 6, w6)          # shiny tin badge specular dot!
        c.set(bx + 1, 6, c_hi)
        c.set(bx, 7, c_hi)
        c.set(bx + 1, 7, c_lo)

    # Row 2 (y=9..10): x=6..7 (Cyan), x=9..10 (Pink), x=12..13 (Orange), x=15..16 (Blue)
    badges_bot = [
        (6, tl5, tl4),
        (9, pk5, rd4),
        (12, o5, o4),
        (15, bl5, bl3),
    ]
    for bx, c_hi, c_lo in badges_bot:
        c.set(bx, 9, w6)
        c.set(bx + 1, 9, c_hi)
        c.set(bx, 10, c_hi)
        c.set(bx + 1, 10, c_lo)

    # Diagonal clear PVC window reflection highlight on right side of window (x=18..19)
    c.set(19, 6, w6)
    c.set(18, 7, gl6)
    c.set(18, 8, gl5)
    c.hline(5, 19, 11, gl4)

    # --- 4. Right: Dangling Cute White Cat/Bunny Plush Mascot Charm on Gold Chain (x=22..30, y=5..13) ---
    # Golden ball-chain linking from right bag handle ring down to charm (x=22..26, y=5..7)
    c.set(22, 5, y5)
    c.set(24, 6, y5)
    c.set(26, 7, y4)
    # Cute white plush cat-mascot charm head & ears (x=25..29, y=8..12)
    c.set(25, 8, pk5)             # left pink inner ear
    c.set(29, 8, pk5)             # right pink inner ear
    c.rect(25, 9, 29, 12, w6)
    c.vline(29, 9, 12, cw4)
    c.set(26, 10, kr1)            # left bead eye
    c.set(28, 10, kr1)            # right bead eye
    c.set(27, 11, pk4)            # tiny pink nose/bow
    c.hline(26, 28, 13, tl5)      # cyan collar ribbon under mascot head

    c.save("jp-j10-ita-bag-badges")


# ---------------------------------------------------------------------------
# 6. jp-j10-tcg-deck-sleeves (32x16, 2x1, C)
# Blue plastic TCG deck box beside fanned shiny holographic trading cards and tiny dice.
# ---------------------------------------------------------------------------
def gen_tcg_deck_sleeves() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    nv1, nv2, nv3 = P["navy"][1:4]
    y3, y4, y5 = P["yellow"][3:6]
    pk3, pk4, pk5 = P["pink"][3:6]
    tl3, tl4, tl5 = P["teal"][3:6]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    rd3, rd4, rd5 = P["red"][3:6]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    mp2, mp3 = P["maple"][2], P["maple"][3]

    # Contact shadows (blue deck box + fanned holographic cards + 2 damage-counter dice)
    c.rect(3, 5, 11, 14, sh)
    c.rect(13, 4, 26, 14, sh)
    c.rect(27, 6, 31, 9, sh)
    c.rect(28, 11, 31, 14, sh)

    # --- 1. Left: Cobalt-Blue Polypropylene 3/4 TCG Deck Box (x=2..10, y=3..13) ---
    c.rect(2, 3, 10, 13, bl1)
    # 3/4 rectangular hinged top lid plane (x=2..9, y=3..5)
    c.rect(2, 3, 9, 5, bl5)
    c.hline(2, 9, 3, gl6)         # crisp top-left plastic edge highlight
    c.hline(2, 9, 6, bl4)         # front lid crease
    # Front body with angled V-clasp flap & white sleeved deck edge peeking at seam (y=7..13)
    c.rect(2, 7, 9, 12, bl3)
    c.vline(2, 6, 12, bl4)
    c.hline(3, 8, 7, w6)          # white sleeved card stack visible inside lid gap!
    # Molded V-shaped front snap flap (x=3..8, y=8..10) with golden mana/star emblem!
    c.rect(3, 8, 8, 9, bl4)
    c.hline(4, 7, 10, bl4)
    c.set(5, 9, y5)               # golden TCG crest on clasp
    c.set(6, 9, w6)
    c.hline(3, 8, 11, bl2)        # shadow under clasp flap

    # --- 2. Center: Three Fanned Holographic Foil Trading Cards in Glossy Sleeves (x=12..25, y=2..13) ---
    # Card A (Back-left fanned card: Dark-attribute Magenta/Crimson sleeve, x=12..17, y=3..12)
    c.rect(12, 3, 17, 12, mp2)
    c.rect(12, 3, 16, 11, pk4)
    c.vline(12, 3, 11, pk5)
    c.rect(13, 4, 15, 7, nv2)     # card art corner peeking out
    c.set(14, 5, pk5)

    # Card B (Middle fanned card: Emerald-Teal Dragon/Wind sleeve, x=15..21, y=2..11)
    c.rect(15, 2, 21, 11, tl3)
    c.rect(15, 2, 20, 10, tl5)
    c.hline(15, 20, 2, w6)
    c.rect(16, 3, 19, 6, nv1)
    c.set(17, 4, tl5)
    c.set(18, 5, y5)

    # Card C (Front-right Hero Card: Gold-Bordered Rainbow Holographic Ultra-Rare! x=18..25, y=3..13)
    c.rect(18, 3, 25, 13, y3)     # golden foil border shadow
    c.rect(18, 3, 24, 12, y5)     # gleaming gold foil card frame
    c.hline(18, 23, 3, w6)        # glossy sleeve top specular edge
    # Holographic rainbow foil artwork box (x=19..23, y=4..8)
    c.rect(19, 4, 23, 8, nv2)
    c.line(19, 7, 22, 4, gl6)     # diagonal holographic cyan prism shimmer!
    c.line(20, 8, 23, 5, pk5)     # adjacent magenta holo foil band!
    c.set(21, 5, w6)              # dazzling foil sparkle core!
    c.set(22, 7, y5)
    # Rarity stars bar (y=9) + ivory rules/ATK-DEF text box at bottom (x=19..23, y=10..11)
    c.hline(19, 23, 9, y4)
    c.set(20, 9, rd5)             # attribute orb / star
    c.set(22, 9, w6)
    c.rect(19, 10, 23, 11, cr6)
    c.hline(20, 22, 11, cw3)      # micro rules text line

    # --- 3. Right: Two Tiny Acrylic TCG Damage-Counter Dice (x=26..30, y=4..13) ---
    # Upper ruby-red cube die (x=26..29, y=4..7)
    c.rect(26, 4, 29, 7, rd3)
    c.rect(26, 4, 28, 6, rd5)
    c.set(26, 4, w6)              # white pip 1
    c.set(28, 6, w6)              # white pip 2
    # Lower ivory-white cube die (x=27..30, y=9..12)
    c.rect(27, 9, 30, 12, cw3)
    c.rect(27, 9, 29, 11, w6)
    c.set(27, 9, bl4)             # blue pip 1
    c.set(28, 10, rd4)            # red center pip (1-pip / crit face!)
    c.set(29, 11, bl4)            # blue pip 3

    c.save("jp-j10-tcg-deck-sleeves")


# ---------------------------------------------------------------------------
# 7. jp-j10-gunpla-runner-np (32x16, 2x1, C)
# Plastic model parts sprue runner frame, blue hobby nippers and tiny red/white paint jar.
# ---------------------------------------------------------------------------
def gen_gunpla_runner_np() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    gl4, gl5, gl6 = P["glass"][4:7]

    # Contact shadows (open-grid sprue runner + blue hobby nippers + two hobby paint jars)
    c.box(3, 3, 15, 14, sh)
    c.hline(3, 15, 8, sh)
    c.vline(9, 3, 14, sh)
    c.ellipse(19.5, 12.6, 3.6, 1.5, sh)
    c.ellipse(27.0, 12.8, 3.4, 1.5, sh)

    # --- 1. Left: Multi-Part Mecha Plastic Model Sprue Runner Frame (x=2..14, y=2..13) ---
    # Outer rectangular plastic sprue runner frame with central cross-bars (leaving open transparent/shadow gaps!)
    c.box(2, 2, 14, 13, st4)
    c.hline(2, 13, 2, st6)        # top-lit sprue runner bar
    c.vline(2, 2, 12, st6)        # left-lit sprue runner bar
    c.hline(3, 13, 7, st5)        # horizontal center sprue divider
    c.vline(8, 3, 12, st5)        # vertical center sprue divider
    # Tiny alphabetical runner tag tab ('A') at top-left corner (x=3..4, y=2)
    c.rect(3, 2, 4, 3, bl5)

    # Quadrant 1 (Top-Left, x=3..7, y=3..6): Molded White Mecha Shoulder Armor Piece on gates!
    c.set(5, 3, st4)              # top sprue gate nub
    c.set(3, 5, st4)              # left sprue gate nub
    c.rect(4, 4, 6, 6, w6)
    c.set(6, 6, cw3)

    # Quadrant 2 (Top-Right, x=9..13, y=3..6): Molded Crimson-Red Shield / Torso Armor Piece!
    c.set(11, 3, st4)             # top gate
    c.set(13, 5, st4)             # right gate
    c.rect(10, 4, 12, 6, rd4)
    c.set(10, 4, rd5)
    c.set(11, 5, w6)              # white crest detail

    # Quadrant 3 (Bottom-Left, x=3..7, y=8..12): Golden V-Fin Crest Part on gates!
    c.set(5, 8, st4)
    c.set(4, 9, y5)
    c.set(5, 10, y5)
    c.set(6, 9, y5)
    c.set(5, 11, y4)

    # Quadrant 4 (Bottom-Right, x=9..13, y=8..12): Empty Snipped Slot! (Only tiny cut gate stubs remain!)
    c.set(11, 8, st5)             # snipped top gate stub
    c.set(9, 10, st5)             # snipped left gate stub
    c.set(13, 10, st3)            # snipped right gate stub

    # --- 2. Center: Precision Blue Single-Blade Hobby Nippers ('GodHand' style, x=16..22, y=2..13) ---
    # Sharp gleaming steel cutting jaws closed/slightly poised at top (x=18..20, y=2..5)
    c.set(19, 2, w6)              # needle-sharp cutter tip!
    c.set(18, 3, w6)
    c.set(20, 3, st5)
    c.set(18, 4, st6)
    c.set(19, 4, kr2)             # jaw slit
    c.set(20, 4, st4)
    # Brushed steel pivot joint with dark screw pin at center (x=18..20, y=5..6)
    c.rect(18, 5, 20, 6, st5)
    c.set(18, 5, st6)
    c.set(19, 6, kr1)             # pivot screw
    # Twin curved royal-blue rubberized ergonomic handles flaring downward (x=16..22, y=7..13)
    # Left handle curve (x=16..18, y=7..13)
    c.set(17, 7, bl5)
    c.set(18, 7, bl4)
    c.rect(16, 8, 17, 11, bl5)
    c.set(17, 10, bl4)
    c.rect(16, 12, 17, 13, bl4)
    # Right handle curve (x=20..22, y=7..13)
    c.set(20, 7, bl4)
    c.set(21, 7, bl3)
    c.rect(21, 8, 22, 11, bl4)
    c.vline(22, 8, 12, bl2)
    c.rect(21, 12, 22, 13, bl3)

    # --- 3. Right: Two Miniature Hobby Lacquer Paint Jars (Red & White pots, x=24..30, y=2..13) ---
    # Back-top jar: White Base-Primer Jar with sky-blue ridged screw cap (x=25..29, y=2..7)
    c.hline(26, 28, 2, bl5)
    c.rect(25, 3, 29, 4, bl4)
    c.set(25, 3, bl5)
    c.rect(25, 5, 29, 7, w6)
    c.vline(29, 5, 7, cw3)

    # Front-bottom jar: Glossy Mecha-Red Acrylic Paint Jar (x=24..29, y=7..13)
    c.hline(25, 28, 7, rd5)       # red ridged cap top oval
    c.rect(24, 8, 29, 9, rd4)     # ridged cap side
    c.set(24, 8, rd5)
    c.set(26, 8, rd5)
    c.hline(24, 29, 10, gl6)      # clear glass jar neck shoulder
    c.rect(24, 11, 29, 12, rd3)   # rich red pigment visible through glass jar
    c.vline(24, 11, 12, rd5)
    c.rect(26, 11, 28, 12, w6)    # tiny white Mr.Color label sticker on jar front!
    c.set(27, 11, bl4)
    c.hline(25, 28, 13, rd2)

    c.save("jp-j10-gunpla-runner-np")


# ---------------------------------------------------------------------------
# 8. jp-j10-cheki-polaroids (32x16, 2x1, C)
# Fanned instant polaroid cheki photos decorated with pink and yellow hearts beside glitter markers.
# ---------------------------------------------------------------------------
def gen_cheki_polaroids() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    pk2, pk3, pk4, pk5 = P["pink"][2:6]
    rd4, rd5 = P["red"][4], P["red"][5]
    y3, y4, y5 = P["yellow"][3:6]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    nv1, nv2, nv3 = P["navy"][1:4]
    ink1, ink2 = P["ink"][1], P["ink"][2]
    bl4 = P["blue"][4]

    # Contact shadows (two fanned cheki polaroid prints + two glitter deco markers)
    c.rect(3, 5, 12, 14, sh)
    c.rect(12, 4, 22, 13, sh)
    c.rect(24, 4, 27, 14, sh)
    c.rect(28, 5, 31, 14, sh)

    # --- 1. Left: Fanned Instant Cheki Polaroid Card #1 (x=2..11, y=3..13) ---
    # Classic thick white instant-film frame with wide bottom signature margin!
    c.rect(2, 3, 11, 13, cw3)
    c.rect(2, 3, 10, 12, w6)
    # Glossy square instant photo area (x=3..9, y=4..9)
    c.rect(3, 4, 9, 9, nv2)
    c.hline(3, 9, 4, nv3)
    # Cute pastel deco illustration & Posca doodles inside photo #1 (ribbon + yellow star + cyan heart!)
    c.rect(5, 6, 7, 8, pk4)       # pastel pink ribbon/heart centerpiece
    c.set(5, 6, pk5)
    c.set(6, 5, w6)               # frilly white maid-headband lace motif!
    c.set(4, 5, y5)               # yellow deco star doodle!
    c.set(8, 5, tl5)              # cyan glitter sparkle doodle!
    c.set(8, 8, y5)
    # Wide white bottom Polaroid chin (y=10..12) with pink marker autograph squiggle!
    c.hline(4, 7, 11, pk4)
    c.set(8, 11, rd5)

    # --- 2. Center: Foreground Hero Cheki Polaroid Card #2 with Pink & Yellow Deco Hearts (x=11..21, y=2..12) ---
    c.rect(11, 2, 21, 12, cw2)
    c.rect(11, 2, 20, 11, w6)
    # Glossy photo window (x=12..19, y=3..8)
    c.rect(12, 3, 19, 8, ink1)
    c.rect(13, 4, 18, 8, ink2)
    # Cute bright Posca Pink Heart & Sunny-Yellow Heart drawn right onto the Cheki corner/border!
    # Pink heart doodle on upper-left of photo (x=12..14, y=3..5)
    c.set(12, 3, pk5)
    c.set(14, 3, pk5)
    c.hline(12, 14, 4, pk4)
    c.set(13, 5, pk4)
    # Sunny-yellow heart/star doodle on upper-right of photo (x=17..19, y=3..5)
    c.set(17, 3, y5)
    c.set(19, 3, y5)
    c.hline(17, 19, 4, y5)
    c.set(18, 5, y4)
    # Glowing cyan/white stage light & pastel motif in photo center (x=15..16, y=6..7)
    c.rect(15, 6, 16, 7, gl6)
    c.set(15, 6, w6)
    c.set(14, 7, pk5)
    c.set(17, 7, pk5)
    # Wide white bottom Polaroid signature chin (y=9..11) with colorful idol autograph & heart!
    c.hline(12, 15, 10, bl4)      # blue marker date/autograph
    c.set(17, 10, rd5)            # tiny red heart signature
    c.set(18, 10, pk5)

    # --- 3. Right: Pair of Glitter & Pastel Posca Deco Paint Markers (x=23..30, y=2..13) ---
    # Marker A (Left upright: Neon-Pink Posca Deco Pen, x=23..25, y=2..12)
    c.rect(23, 2, 25, 5, pk4)     # pink marker cap
    c.vline(23, 2, 5, pk5)
    c.vline(25, 3, 5, pk3)        # pocket clip ridge
    c.rect(23, 6, 25, 11, w6)     # white marker barrel
    c.vline(25, 6, 11, cw4)
    c.hline(23, 25, 8, pk5)       # pink glitter color-indicator band on barrel
    c.hline(23, 24, 9, pk4)
    c.hline(23, 25, 12, pk4)      # pink end plug

    # Marker B (Right slightly staggered: Sunny-Gold Glitter Deco Pen, x=27..29, y=3..13)
    c.rect(27, 3, 29, 6, y4)      # sunny yellow marker cap
    c.vline(27, 3, 6, y5)
    c.set(27, 3, w6)              # glitter cap sparkle
    c.rect(27, 7, 29, 12, cw5)    # metallic silver-glitter barrel
    c.vline(27, 7, 12, w6)
    c.vline(29, 7, 12, cw3)
    c.hline(27, 29, 9, y5)        # golden glitter label band
    c.hline(27, 28, 10, tl5)      # holo sparkle accent on band
    c.hline(27, 29, 13, y4)

    c.save("jp-j10-cheki-polaroids")


# ---------------------------------------------------------------------------
# 9. jp-j10-arcade-tokens-glv (32x16, 2x1, C)
# Neat stack of silver 100-yen arcade coins beside white rhythm-game knit gloves and IC card.
# ---------------------------------------------------------------------------
def gen_arcade_tokens_glv() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    w4, w5, w6 = P["white"][4:7]
    cw1, cw2, cw3, cw4, cw5 = P["coolwhite"][1:6]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl6 = P["glass"][6]
    rd4, rd5 = P["red"][4], P["red"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    pk4 = P["pink"][4]

    # Contact shadows (two 100-yen coin stacks + pair of white knit gloves + arcade IC card)
    c.ellipse(6.0, 12.8, 4.8, 1.8, sh)
    c.ellipse(16.8, 12.6, 5.2, 2.0, sh)
    c.rect(24, 5, 31, 14, sh)

    # --- 1. Left: Neat Akiba Game-Center 100-Yen Silver Coin Stacks (x=2..10, y=3..13) ---
    # Tall primary stack of eight 100-yen coins (x=2..6, y=3..12)
    # Gleaming elliptical top coin face (y=3..4)
    c.hline(3, 5, 3, w6)
    c.hline(2, 6, 4, st6)
    c.set(4, 4, st4)              # engraved '100' numeral dot in center of top coin!
    # Crisp alternating ribbed silver coin rims down the vertical cylinder (y=5..12)
    for cy in range(5, 13):
        if cy % 2 == 1:
            c.hline(2, 6, cy, st6)
            c.set(2, cy, w6)      # bright left milled-edge glint
            c.set(6, cy, st4)
        else:
            c.hline(2, 6, cy, st4)
            c.set(6, cy, st2)

    # Shorter secondary stack of four 100-yen coins beside it (x=6..10, y=8..13)
    c.hline(7, 9, 8, w6)
    c.hline(6, 10, 9, st6)
    c.set(8, 9, st4)
    for cy in range(10, 14):
        if cy % 2 == 0:
            c.hline(6, 10, cy, st6)
            c.set(6, cy, w6)
            c.set(10, cy, st4)
        else:
            c.hline(6, 10, cy, st4)
            c.set(10, cy, st2)

    # --- 2. Center: Pair of White Rhythm-Game Knit Cotton Gloves (maimai/Chunithm style, x=12..21, y=2..13) ---
    # Back slightly offset left glove peeking underneath on left/top (x=12..16, y=3..11)
    c.vline(12, 4, 6, cw4)        # back glove pinky finger
    c.vline(13, 3, 6, w5)         # back glove ring finger
    c.vline(15, 2, 5, w5)         # back glove middle finger
    c.rect(12, 6, 15, 10, cw4)
    c.hline(12, 15, 11, tl4)      # cyan elastic wrist band of back glove

    # Foreground crisp snow-white 5-finger knit glove (x=14..21, y=3..13)
    # Four distinct separated fingers at top (x=14, 16, 18, 20; y=3..7) so silhouette screams "GLOVE"!
    c.vline(14, 5, 7, w6)         # pinky finger
    c.vline(15, 6, 7, cw2)        # finger gap shadow
    c.vline(16, 3, 7, w6)         # ring finger
    c.vline(17, 5, 7, cw2)        # finger gap shadow
    c.vline(18, 3, 7, w6)         # middle finger (tallest)
    c.set(18, 2, w6)
    c.vline(19, 5, 7, cw2)        # finger gap shadow
    c.vline(20, 4, 7, w6)         # index finger
    # Angled thumb protruding on right side (x=21, y=7..9)
    c.set(21, 7, w6)
    c.set(21, 8, w5)
    c.set(21, 9, cw3)
    # Soft white knit palm & back-of-hand body (x=14..20, y=7..10) with grip dot hint
    c.rect(14, 7, 20, 10, w6)
    c.vline(20, 8, 10, w5)
    c.set(16, 9, cw4)             # subtle knit grip texture
    c.set(18, 9, cw4)
    # Ribbed elastic wrist cuff at bottom with sporty pink/cyan rhythm-gamer trim stripe (x=15..19, y=11..13)
    c.hline(15, 19, 11, pk4)      # vibrant pink elastic cuff stripe!
    c.hline(15, 19, 12, w6)
    c.hline(15, 19, 13, cw3)

    # --- 3. Right: Arcade Amusement IC Save Pass Card ('Aime / e-amusement', x=23..30, y=4..13) ---
    c.rect(23, 4, 30, 13, cw2)
    c.rect(23, 4, 29, 12, w6)
    # Vivid arcade red & electric-blue graphic header + contactless wave / IC chip!
    c.hline(23, 29, 4, rd5)       # classic red top arcade pass banner!
    c.hline(23, 29, 5, rd4)
    c.set(24, 4, w6)
    # Swooshing cyan-blue wave across center of white card (y=7..9)
    c.hline(24, 28, 7, gl6)
    c.hline(23, 29, 8, bl5)
    c.hline(25, 29, 9, bl4)
    # Tiny golden contactless IC emblem & barcode strip at bottom (y=10..11)
    c.set(24, 10, y5)
    c.set(25, 10, y4)
    c.hline(24, 28, 11, cw3)

    c.save("jp-j10-arcade-tokens-glv")


# ---------------------------------------------------------------------------
# 10. jp-j10-manga-energy-cn (32x16, 2x1, C)
# Two colorful thick manga tankobon volumes, illustrated plastic clear-file and cyan energy drink can.
# ---------------------------------------------------------------------------
def gen_manga_energy_cn() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    y3, y4, y5 = P["yellow"][3:6]
    gr3, gr4, gr5 = P["green"][3:6]
    bl3, bl4, bl5 = P["blue"][3:6]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    tl3, tl4, tl5 = P["teal"][3:6]
    gl4, gl5, gl6 = P["glass"][4:7]
    st4, st5, st6 = P["steel"][4:7]

    # Contact shadows (stacked manga volumes + plastic clear-file + energy drink can)
    c.rect(3, 6, 13, 14, sh)
    c.rect(15, 4, 23, 14, sh)
    c.ellipse(27.0, 13.0, 3.3, 1.4, sh)

    # --- 1. Left: Stack of Two Thick Japanese Manga Tankobon Volumes (x=2..12, y=3..13) ---
    # Bottom Volume (Emerald-Green Shonen Tankobon peeking out below, x=2..11, y=8..13)
    c.rect(2, 8, 11, 13, gr3)
    # Green spine on left (x=2..3, y=8..13) with white/yellow volume number box
    c.vline(2, 8, 12, gr5)
    c.set(2, 11, y5)
    # Thick white paper page-block front & right thickness of bottom book (x=3..10, y=11..12)
    c.hline(3, 10, 11, w5)
    c.hline(3, 10, 12, cw3)
    c.hline(2, 11, 13, gr4)       # bottom green back-cover lip

    # Top Volume (Crimson-Red & Yellow New-Release Manga with Paper Obi Belly-Band! x=3..12, y=3..10)
    c.rect(3, 3, 12, 10, rd2)
    # Crimson curved spine along left edge (x=3..4, y=3..10)
    c.vline(3, 3, 9, rd5)
    c.vline(4, 3, 8, rd4)
    c.set(3, 5, w6)               # tiny white spine volume number box!
    # Illustrated manga front cover (x=5..11, y=3..6)
    c.rect(5, 3, 11, 6, cr6)
    c.hline(5, 10, 3, rd5)        # bold red magazine title logo across top!
    c.rect(6, 4, 9, 6, bl4)       # dynamic blue/gold cover illustration panel
    c.set(7, 4, y5)
    c.set(8, 5, pk5)
    # Iconic Japanese bookstore promotional paper 'Obi' wraparound belly-band across lower cover (y=7..8)!
    c.hline(3, 11, 7, y5)
    c.hline(4, 11, 8, y4)
    c.set(6, 7, rd5)              # bold red 'NEW / TV ANIME!' promo stamp on obi!
    c.set(9, 7, kr1)
    # Thick white 3/4 paper page-block front edge of top manga volume (x=4..11, y=9..10)
    c.hline(4, 11, 9, w6)
    c.hline(4, 11, 10, cw4)
    c.vline(12, 4, 9, cw3)        # right fore-edge page stack

    # --- 2. Center: Glossy Illustrated A4 Anime Plastic Clear-File Folder (x=14..22, y=2..13) ---
    c.rect(14, 2, 22, 13, bl3)
    c.rect(14, 2, 21, 12, bl5)
    # Translucent clear polypropylene outer border & semicircular thumb notch on right edge (x=21, y=6)
    c.hline(14, 21, 2, gl6)
    c.vline(14, 2, 12, w6)        # welded left folder spine seam
    c.set(21, 6, gl4)             # classic clear-file thumb cutout notch!
    # Vibrant anime key-visual print on folder (pastel pink emblem, golden star & sky backdrop, x=15..20, y=3..11)
    c.rect(16, 4, 19, 8, pk4)
    c.rect(16, 4, 18, 6, pk5)
    c.set(17, 5, cr6)
    c.set(19, 3, y5)              # golden star motif
    c.hline(15, 20, 10, y5)       # yellow title banner across bottom of clear-file
    # Crisp diagonal glossy plastic specular reflection streak!
    c.line(15, 8, 19, 4, w6)
    c.set(16, 8, gl6)

    # --- 3. Right: Chilled Black-and-Cyan Gamer Energy Drink Aluminum Can (x=24..29, y=3..13) ---
    # Brushed silver aluminum pull-tab top ellipse (x=24..29, y=3..4)
    c.hline(25, 28, 3, w6)
    c.hline(24, 29, 4, st6)
    c.set(27, 4, kr1)             # dark popped drink-opening tab!
    c.set(25, 4, w6)
    # Matte charcoal-black aluminum cylinder body (x=24..29, y=5..12)
    c.rect(24, 5, 29, 12, kr1)
    c.vline(24, 5, 12, kr3)       # left cylindrical metallic sheen
    c.vline(25, 5, 12, kr2)
    # Electric neon-cyan top & bottom rim stripes + glowing cyan lightning/claw energy logo!
    c.hline(24, 29, 5, tl5)
    c.set(24, 5, w6)
    # Glowing vertical cyan energy-bolt emblem down center of dark can (x=26..27, y=7..10)
    c.set(27, 7, gl6)
    c.set(26, 8, w6)
    c.set(27, 8, tl5)
    c.set(26, 9, tl5)
    c.set(27, 10, tl4)
    c.hline(24, 29, 12, tl4)
    # Silver tapered aluminum bottom chime rim (x=25..28, y=13)
    c.hline(25, 28, 13, st5)
    c.set(25, 13, st6)

    c.save("jp-j10-manga-energy-cn")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j10-famicom-cart-set", 2, 1, "C"),
    ("jp-j10-gacha-capsules-p", 2, 1, "C"),
    ("jp-j10-omurice-parfait", 2, 1, "C"),
    ("jp-j10-penlights-towel", 2, 1, "C"),
    ("jp-j10-ita-bag-badges", 2, 1, "C"),
    ("jp-j10-tcg-deck-sleeves", 2, 1, "C"),
    ("jp-j10-gunpla-runner-np", 2, 1, "C"),
    ("jp-j10-cheki-polaroids", 2, 1, "C"),
    ("jp-j10-arcade-tokens-glv", 2, 1, "C"),
    ("jp-j10-manga-energy-cn", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 264
    cell_h = 200
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J10 Akihabara, Otaku, Game Shop, Gacha & Maid Cafe - Final Batch j10_b10 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 14 + (116 - up.height) // 2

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
        ty = y0 + cell_h - sprite.height - 14
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j10-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_famicom_cart_set()
    gen_gacha_capsules_p()
    gen_omurice_parfait()
    gen_penlights_towel()
    gen_ita_bag_badges()
    gen_tcg_deck_sleeves()
    gen_gunpla_runner_np()
    gen_cheki_polaroids()
    gen_arcade_tokens_glv()
    gen_manga_energy_cn()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
