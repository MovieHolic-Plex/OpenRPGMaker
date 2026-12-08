#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c02_b08
(빨래건조대·세탁 바구니·청소도구 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
PREVIEW_PATH = Path(__file__).resolve().parent / "preview_4x.png"


def load_palette():
    with open(PALETTE_PATH, "r", encoding="utf-8") as f:
        raw = json.load(f)["ramps"]
    ramps = {}
    for name, hexes in raw.items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
        ramps[name] = cols
    return ramps


P = load_palette()


def c(ramp: str, idx: int):
    arr = P[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, col):
        if 0 <= x < self.w and 0 <= y < self.h and col is not None:
            self.px[x, y] = col

    def get(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, col)

    def box(self, x1: int, y1: int, x2: int, y2: int, col):
        self.hline(x1, x2, y1, col)
        self.hline(x1, x2, y2, col)
        self.vline(x1, y1, y2, col)
        self.vline(x2, y1, y2, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col):
        x_min = int(cx - rx - 1)
        x_max = int(cx + rx + 1)
        y_min = int(cy - ry - 1)
        y_max = int(cy + ry + 1)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def save(self, name: str):
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(OUT_DIR / f"{name}.png")
        return self.img


# ---------------------------------------------------------------------------
# 1. mo2k-c02-drying-rack-wing (3x2 -> 48x32, Form Class C)
# Open stainless folding wing-type clothes drying rack draped with crisp
# white shirts, jeans, and socks
# ---------------------------------------------------------------------------
def gen_drying_rack_wing():
    cv = Canvas(48, 32)
    sh = c("pavement", 1)
    sh_soft = c("pavement", 2)

    # Grounded 3/4 cast shadow under X-legs and hanging laundry
    cv.hline(14, 36, 27, sh_soft)
    cv.rect(12, 28, 37, 29, sh)
    cv.hline(14, 35, 30, sh)
    cv.hline(6, 13, 28, sh_soft)
    cv.hline(36, 42, 28, sh_soft)

    # Back X-frame legs (darker stainless, grounded at y=26..27)
    cv.line(15, 11, 32, 26, c("steel", 2))
    cv.line(15, 12, 31, 26, c("steel", 3))
    cv.line(32, 11, 15, 26, c("steel", 2))
    cv.line(32, 12, 16, 26, c("steel", 3))
    # Back feet end-caps (blue ABS)
    cv.rect(14, 26, 16, 26, c("navy", 2))
    cv.rect(31, 26, 33, 26, c("navy", 2))
    # Rear stabilizer bar
    cv.hline(16, 31, 26, c("steel", 1))

    # Under-wing folding diagonal struts (open tubular steel)
    cv.line(7, 9, 15, 19, c("steel", 3))
    cv.line(40, 9, 32, 19, c("steel", 3))
    cv.line(6, 12, 14, 22, c("steel", 4))
    cv.line(41, 12, 33, 22, c("steel", 4))

    # Center horizontal drying frame (3/4 plane: y=10 back rail .. y=15 front rail)
    cv.hline(14, 33, 10, c("steel", 3))
    cv.hline(14, 33, 11, c("steel", 5))
    # Internal thin drying wires
    cv.hline(14, 33, 12, c("steel", 4))
    cv.hline(14, 33, 13, c("steel", 4))

    # Left angled wing (x=2..14, rising upward-outward in 3/4)
    # Back edge of left wing: (14,10) -> (3,4)
    cv.line(14, 10, 3, 4, c("steel", 4))
    cv.line(14, 11, 3, 5, c("steel", 6))
    # Inner wing wires
    cv.line(14, 12, 3, 6, c("steel", 4))
    cv.line(14, 13, 2, 7, c("steel", 4))
    # Outer left wing end-bar: (3,4) -> (2,9)
    cv.line(3, 4, 2, 9, c("steel", 5))
    cv.set(2, 9, c("blue", 3))
    cv.set(3, 4, c("blue", 3))

    # Right angled wing (x=33..45, rising upward-outward in 3/4)
    # Back edge of right wing: (33,10) -> (44,4)
    cv.line(33, 10, 44, 4, c("steel", 4))
    cv.line(33, 11, 44, 5, c("steel", 5))
    # Inner wing wires
    cv.line(33, 12, 44, 6, c("steel", 4))
    cv.line(33, 13, 45, 7, c("steel", 3))
    # Outer right wing end-bar: (44,4) -> (45,9)
    cv.line(44, 4, 45, 9, c("steel", 4))
    cv.set(44, 4, c("blue", 3))
    cv.set(45, 9, c("blue", 2))

    # --- Back-row draped garments (occluded by front rods/clothes) ---
    # 1) Left wing back sock (white w/ red stripes, x=5..7, y=5..13)
    cv.rect(5, 5, 7, 11, c("white", 5))
    cv.vline(5, 5, 11, c("white", 6))
    cv.vline(7, 6, 12, c("white", 2))
    cv.hline(5, 7, 7, c("red", 3))
    cv.rect(4, 11, 6, 13, c("white", 4))
    cv.set(4, 12, c("red", 3))
    cv.set(4, 13, c("white", 1))
    cv.vline(7, 11, 12, c("white", 1))

    # 2) Center back: Crisp white cotton shirt (x=16..22, y=10..21)
    cv.rect(16, 10, 22, 12, c("white", 6))  # 3/4 top fold over rod
    cv.hline(16, 22, 9, c("white", 2))
    cv.rect(16, 13, 22, 20, c("white", 5))
    cv.vline(16, 10, 20, c("white", 2))
    cv.vline(22, 10, 20, c("white", 1))
    cv.vline(18, 13, 19, c("white", 3))  # soft fabric fold
    cv.vline(20, 14, 20, c("white", 4))
    cv.hline(16, 22, 21, c("white", 1))
    # Collar / button placket detail
    cv.vline(19, 12, 18, c("coolwhite", 3))

    # 3) Right wing back: Cream-yellow small towel (x=36..39, y=5..15)
    cv.hline(36, 39, 5, c("yellow", 2))
    cv.rect(36, 6, 39, 8, c("yellow", 5))
    cv.rect(36, 9, 39, 14, c("yellow", 4))
    cv.vline(36, 7, 14, c("yellow", 5))
    cv.vline(38, 9, 13, c("yellow", 3))  # soft cloth pleat
    cv.vline(39, 7, 14, c("yellow", 2))
    cv.hline(36, 39, 13, c("orange", 4))
    cv.hline(36, 39, 15, c("yellow", 1))

    # --- Front X-frame legs (brighter stainless, grounded at y=29) ---
    cv.line(14, 15, 33, 29, c("steel", 5))
    cv.line(14, 16, 32, 29, c("steel", 3))
    cv.line(33, 15, 14, 29, c("steel", 5))
    cv.line(33, 16, 15, 29, c("steel", 3))
    # Center X-pivot rivet
    cv.set(23, 22, c("steel", 6))
    cv.set(24, 22, c("steel", 1))
    # Front feet blue plastic caps
    cv.rect(13, 28, 15, 29, c("blue", 3))
    cv.set(13, 28, c("blue", 4))
    cv.hline(13, 15, 29, c("navy", 1))
    cv.rect(32, 28, 34, 29, c("blue", 3))
    cv.set(32, 28, c("blue", 4))
    cv.hline(32, 34, 29, c("navy", 1))

    # Front rail of center & wings (drawn crisp before front clothes drape over it)
    cv.hline(14, 33, 14, c("steel", 6))
    cv.hline(14, 33, 15, c("steel", 3))
    cv.line(14, 14, 2, 8, c("steel", 6))
    cv.line(14, 15, 2, 9, c("steel", 3))
    cv.line(33, 14, 45, 8, c("steel", 5))
    cv.line(33, 15, 45, 9, c("steel", 2))

    # Blue ABS corner hinge joints on frame
    for hx, hy in [(14, 10), (33, 10), (14, 14), (33, 14)]:
        cv.rect(hx - 1, hy, hx + 1, hy + 1, c("blue", 3))
        cv.set(hx - 1, hy, c("blue", 5))
        cv.set(hx + 1, hy + 1, c("navy", 1))

    # --- Front-row draped garments (draped cleanly over front bars!) ---
    # 4) Left wing front: Sky-blue hand towel (x=8..12, y=10..19)
    cv.rect(8, 10, 12, 12, c("glass", 5))
    cv.hline(8, 11, 10, c("glass", 6))
    cv.rect(8, 13, 12, 18, c("glass", 4))
    cv.vline(8, 11, 18, c("glass", 2))
    cv.vline(10, 13, 18, c("glass", 5))
    cv.vline(12, 11, 18, c("glass", 1))
    cv.hline(9, 11, 17, c("white", 5))
    cv.hline(8, 12, 19, c("glass", 1))

    # 5) Center front: Indigo denim jeans (x=19..25, y=13..26)
    # 3/4 folded waistband/thighs over front bar
    cv.hline(19, 25, 12, c("navy", 1))
    cv.rect(19, 13, 25, 15, c("blue", 4))
    cv.hline(19, 24, 13, c("blue", 5))
    # Two distinct denim legs with 1px gap at x=22!
    # Left pant leg (x=19..21, y=16..26)
    cv.rect(19, 16, 21, 24, c("blue", 3))
    cv.vline(19, 13, 25, c("navy", 1))
    cv.vline(20, 16, 23, c("blue", 4))
    cv.vline(21, 16, 25, c("blue", 1))
    cv.hline(19, 21, 24, c("coolwhite", 4))  # turned-up denim cuff!
    cv.hline(19, 21, 25, c("blue", 5))
    cv.hline(19, 21, 26, c("navy", 1))
    # Right pant leg (x=23..25, y=16..26)
    cv.rect(23, 16, 25, 24, c("blue", 3))
    cv.vline(23, 17, 25, c("navy", 2))
    cv.vline(24, 16, 23, c("blue", 4))
    cv.vline(25, 13, 25, c("navy", 1))
    cv.hline(23, 25, 24, c("coolwhite", 4))  # turned-up cuff
    cv.hline(23, 25, 25, c("blue", 4))
    cv.hline(23, 25, 26, c("navy", 1))
    # Gold denim pocket stitch accent
    cv.hline(20, 21, 16, c("cream", 4))
    cv.hline(23, 24, 16, c("cream", 4))

    # 6) Center-right front: Coral-pink towel (x=27..31, y=13..23)
    cv.hline(27, 31, 12, c("pink", 1))
    cv.rect(27, 13, 31, 15, c("pink", 4))
    cv.hline(27, 30, 13, c("pink", 5))
    cv.rect(27, 16, 31, 22, c("pink", 3))
    cv.vline(27, 13, 22, c("pink", 1))
    cv.vline(28, 15, 21, c("pink", 4))
    cv.vline(31, 13, 22, c("pink", 0))
    cv.hline(28, 30, 21, c("pink", 5))
    cv.hline(27, 31, 23, c("pink", 0))

    # 7) Right wing front: Pair of navy & white socks (x=40..44, y=9..18)
    # Sock 1
    cv.rect(40, 9, 41, 15, c("navy", 3))
    cv.vline(40, 9, 15, c("navy", 4))
    cv.hline(40, 41, 11, c("white", 5))
    cv.rect(40, 15, 42, 16, c("white", 5))
    cv.hline(40, 42, 17, c("navy", 1))
    # Sock 2 (staggered)
    cv.rect(43, 8, 44, 13, c("white", 5))
    cv.hline(43, 44, 10, c("blue", 4))
    cv.rect(42, 13, 44, 14, c("blue", 3))
    cv.hline(42, 44, 15, c("navy", 1))

    return cv.save("mo2k-c02-drying-rack-wing")


# ---------------------------------------------------------------------------
# 2. mo2k-c02-drying-rack-tower (2x3 -> 32x48, Form Class C)
# Tall vertical folding laundry drying rack hung with colorful bath towels
# and small garments
# ---------------------------------------------------------------------------
def gen_drying_rack_tower():
    cv = Canvas(32, 48)
    sh = c("pavement", 1)
    sh_soft = c("pavement", 2)

    # Grounded 3/4 floor shadow
    cv.rect(6, 44, 27, 46, sh)
    cv.hline(8, 25, 43, sh_soft)
    cv.hline(7, 26, 47, sh_soft)

    # Back caster wheels (higher y=41..42 for 3/4 depth)
    for wx in (7, 24):
        cv.rect(wx, 41, wx + 1, 42, c("kuro", 1))
        cv.set(wx, 41, c("kuro", 3))

    # Base 3/4 side stabilizer bars (back y=40 to front y=44)
    cv.line(7, 40, 5, 44, c("coolwhite", 3))
    cv.line(8, 40, 6, 44, c("coolwhite", 4))
    cv.line(24, 40, 26, 44, c("coolwhite", 3))
    cv.line(23, 40, 25, 44, c("coolwhite", 2))
    cv.hline(8, 23, 40, c("steel", 2))  # back bottom cross-bar

    # Back vertical stainless side poles (x=7, x=24, y=6..40)
    cv.vline(7, 6, 40, c("steel", 3))
    cv.vline(8, 6, 40, c("steel", 2))
    cv.vline(24, 6, 40, c("steel", 3))
    cv.vline(23, 6, 40, c("steel", 1))

    # Tier back wires (y=6, y=16, y=28)
    for ty in (6, 16, 28):
        cv.hline(7, 24, ty, c("steel", 3))

    # --- Top Carousel Clip Hanger & Small Garments (y=2..15) ---
    # Top horizontal support bar linking tower side posts (y=7)
    cv.hline(6, 25, 7, c("steel", 4))
    # Central top hub & clip frame (3/4 oval hanger arms)
    cv.hline(15, 16, 2, c("steel", 5))
    cv.vline(15, 3, 6, c("blue", 4))
    cv.vline(16, 3, 6, c("blue", 2))
    cv.hline(9, 22, 4, c("blue", 4))
    cv.hline(8, 23, 5, c("coolwhite", 5))
    cv.hline(9, 22, 6, c("blue", 2))
    # Tiny white clothespins along y=6..7
    for px_x in (9, 13, 18, 21):
        cv.vline(px_x, 6, 7, c("white", 6))

    # Clipped small garments dangling cleanly with air gaps!
    # 1) Pink sock (x=9..10, y=8..13)
    cv.rect(9, 8, 10, 12, c("pink", 4))
    cv.vline(9, 8, 12, c("pink", 5))
    cv.set(8, 12, c("pink", 3))
    cv.hline(8, 10, 13, c("pink", 1))
    # 2) Crisp white handkerchief / baby tee (x=12..15, y=8..14)
    cv.rect(12, 8, 15, 13, c("white", 5))
    cv.vline(12, 8, 13, c("white", 6))
    cv.vline(15, 8, 13, c("white", 2))
    cv.hline(12, 15, 14, c("white", 1))
    # 3) Sunny yellow sock (x=17..18, y=8..13)
    cv.rect(17, 8, 18, 12, c("yellow", 4))
    cv.set(17, 8, c("yellow", 5))
    cv.hline(17, 19, 12, c("white", 5))
    cv.hline(17, 19, 13, c("yellow", 1))
    # 4) Sky-blue sock (x=21..22, y=8..13)
    cv.rect(21, 8, 22, 12, c("glass", 4))
    cv.vline(21, 8, 12, c("glass", 5))
    cv.hline(21, 22, 13, c("glass", 1))

    # --- Middle Tier Wire Grid & Colorful Bath Towels (y=16..27) ---
    cv.hline(6, 25, 17, c("steel", 4))
    cv.hline(5, 26, 18, c("steel", 5))
    cv.hline(5, 26, 19, c("steel", 3))

    # Left Middle: Lush coral-rose bath towel (x=7..14, y=17..26)
    cv.hline(7, 14, 16, c("pink", 1))
    cv.rect(7, 17, 14, 19, c("pink", 5))  # 3/4 top fold
    cv.rect(7, 20, 14, 25, c("pink", 3))
    cv.vline(7, 17, 25, c("pink", 1))
    cv.vline(8, 18, 25, c("pink", 4))
    cv.vline(11, 20, 25, c("pink", 2))
    cv.vline(14, 17, 25, c("pink", 0))
    cv.hline(8, 13, 24, c("white", 5))  # crisp white jacquard stripe
    cv.hline(7, 14, 26, c("pink", 0))

    # Right Middle: Mint-teal bath towel (x=17..24, y=17..27) — x=15..16 open gap!
    cv.hline(17, 24, 16, c("teal", 1))
    cv.rect(17, 17, 24, 19, c("teal", 5))
    cv.rect(17, 20, 24, 26, c("teal", 3))
    cv.vline(17, 17, 26, c("teal", 1))
    cv.vline(18, 18, 26, c("teal", 4))
    cv.vline(21, 20, 26, c("teal", 4))
    cv.vline(24, 17, 26, c("teal", 0))
    cv.hline(18, 23, 25, c("teal", 5))
    cv.hline(17, 24, 27, c("teal", 0))

    # --- Lower Tier Wire Grid & Towels (y=28..41) ---
    cv.hline(6, 25, 29, c("steel", 4))
    cv.hline(5, 26, 30, c("steel", 5))
    cv.hline(5, 26, 31, c("steel", 3))

    # Left Lower: Crisp white folded bath towel (x=7..12, y=29..39)
    cv.hline(7, 12, 28, c("white", 2))
    cv.rect(7, 29, 12, 31, c("white", 6))
    cv.rect(7, 32, 12, 38, c("white", 4))
    cv.vline(7, 29, 38, c("white", 1))
    cv.vline(8, 30, 38, c("white", 5))
    cv.vline(12, 29, 38, c("white", 0))
    cv.hline(8, 11, 37, c("blue", 4))
    cv.hline(7, 12, 39, c("white", 0))

    # Center Lower: Indigo blue garment/towel (x=14..18, y=29..38)
    cv.hline(14, 18, 28, c("navy", 1))
    cv.rect(14, 29, 18, 31, c("blue", 5))
    cv.rect(14, 32, 18, 37, c("blue", 3))
    cv.vline(14, 29, 37, c("navy", 1))
    cv.vline(15, 31, 37, c("blue", 4))
    cv.vline(18, 29, 37, c("navy", 0))
    cv.hline(14, 18, 38, c("navy", 0))

    # Right Lower: Warm cream waffle towel (x=20..24, y=29..40)
    cv.hline(20, 24, 28, c("cream", 1))
    cv.rect(20, 29, 24, 31, c("cream", 6))
    cv.rect(20, 32, 24, 39, c("cream", 4))
    cv.vline(20, 29, 39, c("cream", 1))
    cv.vline(21, 31, 39, c("cream", 5))
    cv.vline(24, 29, 39, c("cream", 0))
    cv.hline(20, 24, 40, c("cream", 0))

    # --- Front Vertical Stainless Posts & ABS Hinge Brackets (in foreground!) ---
    # Left front post (x=4..5, y=8..44)
    cv.vline(4, 8, 44, c("steel", 1))
    cv.vline(5, 8, 44, c("steel", 6))
    cv.vline(6, 8, 44, c("steel", 3))
    # Right front post (x=25..27, y=8..44)
    cv.vline(25, 8, 44, c("steel", 4))
    cv.vline(26, 8, 44, c("steel", 5))
    cv.vline(27, 8, 44, c("steel", 1))

    # Front bottom cross-bar
    cv.hline(6, 25, 43, c("steel", 5))
    cv.hline(6, 25, 44, c("steel", 2))

    # Blue & White ABS folding tier brackets on left & right posts
    for by in (7, 17, 29):
        # Left bracket
        cv.rect(4, by, 6, by + 2, c("blue", 3))
        cv.set(4, by, c("blue", 5))
        cv.set(5, by, c("coolwhite", 5))
        cv.set(6, by + 2, c("navy", 1))
        # Right bracket
        cv.rect(25, by, 27, by + 2, c("blue", 3))
        cv.set(25, by, c("coolwhite", 5))
        cv.set(27, by + 2, c("navy", 1))

    # Front caster wheels (y=44..46)
    for wx in (4, 25):
        cv.rect(wx, 44, wx + 2, 44, c("coolwhite", 4))
        cv.rect(wx, 45, wx + 1, 46, c("kuro", 2))
        cv.set(wx, 45, c("steel", 4))
        cv.set(wx + 1, 46, c("kuro", 0))

    return cv.save("mo2k-c02-drying-rack-tower")


# ---------------------------------------------------------------------------
# 3. mo2k-c02-laundry-hamper-2bin (2x2 -> 32x32, Form Class A)
# Dual-compartment bamboo-and-canvas laundry sorter hamper with clothes
# peeking from light/dark bins
# ---------------------------------------------------------------------------
def gen_laundry_hamper_2bin():
    cv = Canvas(32, 32)
    sh = c("pavement", 1)
    sh_soft = c("pavement", 2)

    # Grounded cast shadow
    cv.rect(3, 29, 29, 30, sh)
    cv.hline(4, 28, 31, sh_soft)

    # Strict vertical Class A outer bamboo frame silhouette: x=2..29, y=5..29
    # Top 3/4 Plane: y=5..12 (8px deep horizontal rectangle!)
    cv.rect(2, 5, 29, 12, c("cedar", 4))
    cv.box(2, 5, 29, 12, c("wood", 0))
    # Top bamboo rails highlight
    cv.hline(3, 28, 5, c("wood", 1))
    cv.hline(3, 28, 6, c("cedar", 6))
    cv.vline(3, 6, 11, c("cedar", 5))
    cv.vline(28, 6, 11, c("cedar", 3))
    # Center top bamboo divider (x=15..16)
    cv.rect(15, 6, 16, 11, c("cedar", 5))

    # Left Top Bin Cavity (x=4..14, y=7..10) — LIGHT clothes overflowing!
    cv.rect(4, 7, 14, 10, c("kinari", 0))
    # Overflowing light laundry mounds peeking up to y=3..10
    # Crisp white shirt mound
    cv.rect(5, 4, 9, 9, c("white", 5))
    cv.hline(6, 8, 3, c("white", 6))
    cv.hline(6, 8, 2, c("white", 2))
    cv.vline(5, 4, 9, c("white", 2))
    cv.vline(7, 4, 8, c("white", 6))
    cv.set(8, 7, c("white", 3))
    # Pastel pink & warm cream folded garments peeking beside it
    cv.rect(9, 5, 13, 10, c("pink", 4))
    cv.hline(10, 12, 4, c("pink", 5))
    cv.hline(10, 12, 3, c("pink", 1))
    cv.vline(13, 5, 9, c("pink", 1))
    cv.rect(11, 7, 14, 10, c("cream", 5))
    cv.hline(11, 13, 6, c("cream", 6))
    cv.set(6, 9, c("white", 3))

    # Right Top Bin Cavity (x=17..27, y=7..10) — DARK clothes overflowing!
    cv.rect(17, 7, 27, 10, c("navy", 0))
    # Indigo denim mound
    cv.rect(18, 4, 22, 10, c("blue", 3))
    cv.hline(19, 21, 3, c("blue", 4))
    cv.hline(19, 21, 2, c("navy", 0))
    cv.vline(18, 4, 9, c("navy", 1))
    cv.set(20, 6, c("blue", 5))
    # Navy & forest-teal garments peeking on right
    cv.rect(22, 5, 26, 10, c("navy", 2))
    cv.hline(23, 25, 4, c("navy", 3))
    cv.vline(26, 5, 9, c("navy", 0))
    cv.rect(20, 7, 24, 10, c("teal", 3))
    cv.hline(21, 23, 7, c("teal", 4))

    # Front Bamboo Top Bar (y=11..12) + 1px front bevel + 1px eave shadow (y=13)
    cv.hline(3, 28, 11, c("cedar", 6))
    cv.hline(3, 28, 12, c("cedar", 3))
    cv.hline(3, 28, 13, c("wood", 1))  # crisp 1px eave shadow under top rim!

    # --- Front Vertical Elevation (y=13..29) ---
    # Outer vertical bamboo corner legs & bottom rail
    cv.vline(2, 5, 29, c("wood", 0))
    cv.vline(3, 12, 29, c("cedar", 5))
    cv.vline(4, 13, 27, c("wood", 2))

    cv.vline(29, 5, 29, c("wood", 0))
    cv.vline(28, 12, 29, c("cedar", 3))
    cv.vline(27, 13, 27, c("wood", 1))

    # Center vertical bamboo divider post (x=15..16)
    cv.vline(15, 12, 28, c("cedar", 5))
    cv.vline(16, 12, 28, c("cedar", 3))

    # Bottom bamboo stretcher rail (y=27..28) & feet (y=29)
    cv.hline(3, 28, 27, c("cedar", 4))
    cv.hline(3, 28, 28, c("wood", 1))
    cv.rect(2, 28, 4, 29, c("wood", 0))
    cv.set(3, 28, c("cedar", 4))
    cv.rect(27, 28, 29, 29, c("wood", 0))
    cv.set(28, 28, c("cedar", 3))
    cv.rect(15, 28, 16, 29, c("wood", 1))

    # Left Canvas Sorter Bag ("LIGHT", x=5..14, y=14..26)
    cv.rect(5, 14, 14, 26, c("kinari", 4))
    cv.hline(5, 14, 14, c("kinari", 2))  # under-bar shadow
    cv.vline(5, 14, 26, c("kinari", 5))
    cv.vline(6, 15, 25, c("kinari", 5))
    cv.vline(10, 16, 25, c("kinari", 3))  # soft canvas drape crease
    cv.vline(13, 15, 26, c("kinari", 3))
    cv.vline(14, 14, 26, c("kinari", 1))
    cv.hline(5, 14, 26, c("kinari", 1))
    # Canvas strap tabs looping over top front bamboo rail
    for sx in (6, 12):
        cv.vline(sx, 11, 13, c("kinari", 5))
        cv.set(sx, 13, c("kinari", 2))
    # Crisp "LIGHT" patch tag (x=7..12, y=18..20)
    cv.rect(7, 18, 12, 20, c("kinari", 1))
    cv.rect(8, 19, 11, 19, c("white", 6))

    # Right Canvas Sorter Bag ("DARK", x=17..26, y=14..26)
    cv.rect(17, 14, 26, 26, c("cream", 3))
    cv.hline(17, 26, 14, c("cream", 1))
    cv.vline(17, 14, 26, c("cream", 4))
    cv.vline(21, 16, 25, c("cream", 2))  # soft canvas drape crease
    cv.vline(25, 15, 26, c("cream", 2))
    cv.vline(26, 14, 26, c("cream", 0))
    cv.hline(17, 26, 26, c("cream", 0))
    # Canvas strap tabs over front rail
    for sx in (19, 25):
        cv.vline(sx, 11, 13, c("cream", 4))
        cv.set(sx, 13, c("cream", 1))
    # Crisp "DARK" navy patch tag (x=19..24, y=18..20)
    cv.rect(19, 18, 24, 20, c("cream", 1))
    cv.rect(20, 19, 23, 19, c("navy", 2))

    return cv.save("mo2k-c02-laundry-hamper-2bin")


# ---------------------------------------------------------------------------
# 4. mo2k-c02-laundry-basket-full (1x1 -> 16x16, Form Class A)
# Round perforated cream plastic laundry basket overflowing with freshly
# washed folded towels
# ---------------------------------------------------------------------------
def gen_laundry_basket_full():
    cv = Canvas(16, 16)

    # Grounded cast shadow (y=14..15)
    cv.hline(3, 13, 15, c("pavement", 1))
    cv.hline(12, 14, 14, c("pavement", 1))

    # Overflowing freshly washed folded towels on top (y=1..7, >=5px elliptical cap)
    # Top white fluffy folded towel (x=4..9, y=1..5)
    cv.hline(5, 8, 1, c("white", 2))
    cv.rect(4, 2, 9, 4, c("white", 6))
    cv.set(3, 3, c("white", 2))
    cv.set(4, 4, c("white", 4))
    cv.hline(5, 8, 4, c("white", 3))  # towel fold crease
    # Sky-blue folded towel (right side, x=8..12, y=2..6)
    cv.hline(9, 11, 2, c("glass", 2))
    cv.rect(8, 3, 12, 6, c("glass", 5))
    cv.hline(9, 11, 3, c("glass", 6))
    cv.vline(12, 3, 6, c("glass", 2))
    cv.hline(8, 11, 5, c("glass", 3))
    # Coral-pink towel tucked front-left (x=3..8, y=4..6)
    cv.rect(3, 5, 8, 6, c("pink", 4))
    cv.hline(4, 7, 4, c("pink", 5))
    cv.set(3, 5, c("pink", 2))
    # Sunny yellow corner peeking right-front (x=9..12, y=5..6)
    cv.rect(9, 6, 11, 6, c("yellow", 4))
    cv.set(10, 5, c("yellow", 5))

    # Elliptical Cream Basket Rim & Side Carry Handles (y=5..8)
    # Left handle ear (x=1..2, y=5..7)
    cv.vline(1, 5, 7, c("cream", 1))
    cv.set(2, 5, c("cream", 6))
    cv.set(2, 6, c("pavement", 2))  # handle cutout hole
    cv.set(2, 7, c("cream", 4))
    # Right handle ear (x=13..14, y=5..7)
    cv.vline(14, 5, 7, c("cream", 0))
    cv.set(13, 5, c("cream", 5))
    cv.set(13, 6, c("pavement", 2))
    cv.set(13, 7, c("cream", 3))

    # Front curved basket rim (y=7..8)
    cv.hline(3, 12, 7, c("cream", 6))
    cv.set(2, 7, c("cream", 5))
    cv.set(13, 7, c("cream", 4))
    cv.hline(3, 12, 8, c("cream", 2))  # crisp under-rim shadow

    # Cylindrical/slightly-tapered cream plastic body (x=2..13, y=8..14)
    for y in range(8, 14):
        cv.set(2, y, c("cream", 0))
        cv.set(3, y, c("cream", 5))
        cv.set(4, y, c("cream", 5))
        cv.set(5, y, c("cream", 4))
        cv.set(6, y, c("cream", 4))
        cv.set(7, y, c("cream", 4))
        cv.set(8, y, c("cream", 3))
        cv.set(9, y, c("cream", 3))
        cv.set(10, y, c("cream", 3))
        cv.set(11, y, c("cream", 2))
        cv.set(12, y, c("cream", 2))
        cv.set(13, y, c("cream", 0))

    # Re-apply crisp under-rim shadow on y=8 inside outlines
    cv.hline(3, 7, 8, c("cream", 3))
    cv.hline(8, 12, 8, c("cream", 1))

    # Neat rows of perforated ventilation holes (y=10 and y=12)
    for hx in (4, 6, 8, 10, 11):
        cv.set(hx, 10, c("cream", 1) if hx < 9 else c("cream", 0))
    for hx in (4, 6, 8, 10, 11):
        cv.set(hx, 12, c("cream", 1) if hx < 9 else c("cream", 0))

    # Rounded cylinder bottom base (y=14)
    cv.set(2, 13, c("cream", 0))
    cv.set(13, 13, c("cream", 0))
    cv.hline(3, 12, 14, c("cream", 0))
    cv.hline(4, 8, 13, c("cream", 3))
    cv.hline(9, 11, 13, c("cream", 1))

    return cv.save("mo2k-c02-laundry-basket-full")


# ---------------------------------------------------------------------------
# 5. mo2k-c02-vac-cordless-stand (1x2 -> 16x32, Form Class C)
# Sleek metallic cordless stick vacuum docked vertically on a clean white
# floor charging stand
# ---------------------------------------------------------------------------
def gen_vac_cordless_stand():
    cv = Canvas(16, 32)

    # Grounded cast shadow (y=29..31)
    cv.rect(4, 30, 13, 31, c("pavement", 1))
    cv.hline(12, 14, 29, c("pavement", 2))

    # White freestanding floor charging base (3/4 rounded plate: x=2..13, y=25..29)
    cv.hline(3, 12, 25, c("coolwhite", 1))
    cv.rect(2, 26, 13, 28, c("coolwhite", 5))
    cv.hline(3, 12, 28, c("coolwhite", 4))
    cv.vline(2, 26, 28, c("coolwhite", 1))
    cv.vline(13, 26, 28, c("coolwhite", 0))
    cv.hline(2, 13, 29, c("coolwhite", 0))

    # Rear white charging stand spine (x=9..10, y=6..26)
    cv.vline(9, 6, 26, c("coolwhite", 4))
    cv.vline(10, 6, 26, c("coolwhite", 2))
    cv.vline(11, 7, 25, c("coolwhite", 0))

    # Side-mounted crevice/brush nozzle accessory clipped to stand (x=11..13, y=15..21)
    cv.hline(10, 12, 16, c("coolwhite", 4))  # white clip bracket
    cv.vline(12, 14, 21, c("kuro", 3))
    cv.vline(13, 15, 21, c("kuro", 1))
    cv.set(12, 14, c("steel", 5))

    # Motorized Floor Roller Head resting on base (x=4..10, y=24..28)
    cv.rect(4, 25, 10, 27, c("kuro", 3))
    cv.hline(4, 10, 25, c("steel", 4))  # top hood of roller head
    cv.vline(4, 25, 27, c("kuro", 1))
    cv.vline(10, 25, 27, c("kuro", 0))
    # Fluffy soft-roller brush bar peeking through front window (y=27)
    cv.set(5, 27, c("blue", 4))
    cv.set(6, 27, c("red", 3))
    cv.set(7, 27, c("blue", 4))
    cv.set(8, 27, c("red", 3))
    cv.set(9, 27, c("blue", 3))
    cv.hline(4, 10, 28, c("kuro", 0))
    # Swivel neck joint (x=6..7, y=23..24)
    cv.rect(6, 23, 7, 24, c("kuro", 2))

    # Sleek anodized cobalt-silver metallic wand tube (x=6..7, y=11..22)
    cv.vline(5, 11, 23, c("navy", 1))
    cv.vline(6, 11, 22, c("blue", 5))   # metallic specular highlight
    cv.vline(7, 11, 22, c("blue", 3))   # anodized cobalt mid
    cv.vline(8, 11, 23, c("navy", 0))
    # Quick-release red button latches at top & bottom of wand
    cv.set(6, 12, c("red", 4))
    cv.set(7, 12, c("red", 2))
    cv.set(6, 22, c("red", 4))

    # Upper Handheld Cyclone, Clear Dust Bin & Battery Pack (x=4..11, y=2..11)
    # Top multi-cyclone filter cap (y=2..4)
    cv.hline(5, 8, 2, c("navy", 2))
    cv.hline(5, 8, 3, c("steel", 5))
    # Crimson cyclone cones (y=4..5)
    cv.rect(5, 4, 8, 5, c("red", 3))
    cv.set(5, 4, c("red", 4))
    cv.set(7, 4, c("red", 4))
    cv.vline(4, 3, 10, c("kuro", 1))
    # Clear polycarbonate dust bin (x=5..8, y=6..10)
    cv.rect(5, 6, 8, 10, c("glass", 4))
    cv.vline(5, 6, 10, c("glass", 6))  # bright glass cylinder reflection
    cv.vline(6, 6, 9, c("red", 3))     # inner cyclone shroud visible inside bin!
    cv.vline(8, 6, 10, c("steel", 2))
    cv.hline(5, 8, 10, c("kuro", 2))   # bin bottom seal ring

    # Rear ergonomic handle grip & docked battery pack (x=9..11, y=4..10)
    cv.rect(9, 4, 11, 5, c("kuro", 3))
    cv.vline(11, 5, 9, c("kuro", 2))
    cv.vline(12, 5, 9, c("kuro", 0))
    cv.set(9, 6, c("red", 3))          # red power trigger!
    cv.set(10, 6, c("pavement", 2))    # finger hole gap
    cv.set(10, 7, c("pavement", 2))
    # Docked lithium battery base (x=8..11, y=9..10) with glowing cyan charge LED
    cv.rect(8, 9, 11, 10, c("kuro", 2))
    cv.set(9, 10, c("glass", 6))       # glowing cyan charging indicator LED!

    return cv.save("mo2k-c02-vac-cordless-stand")


# ---------------------------------------------------------------------------
# 6. mo2k-c02-broom-mop-stand (1x2 -> 16x32, Form Class C)
# Compact utility corner stand holding a wooden broom, dustpan, microfiber
# flat mop, and feather duster
# ---------------------------------------------------------------------------
def gen_broom_mop_stand():
    cv = Canvas(16, 32)

    # Grounded cast shadow (y=29..31)
    cv.rect(3, 30, 14, 31, c("pavement", 1))
    cv.hline(13, 14, 29, c("pavement", 2))

    # Compact utility caddy base tray (3/4 tray: x=2..13, y=25..29)
    cv.hline(3, 12, 25, c("coolwhite", 1))
    cv.rect(2, 26, 13, 28, c("coolwhite", 3))  # inner drip tray floor
    cv.hline(3, 12, 26, c("coolwhite", 4))
    cv.vline(2, 26, 29, c("coolwhite", 0))
    cv.vline(13, 26, 29, c("coolwhite", 0))
    cv.hline(3, 12, 28, c("coolwhite", 5))     # front 1px tray rim highlight
    cv.hline(2, 13, 29, c("coolwhite", 1))

    # Rear organizer upright posts & tool gripper bar (y=9..25)
    cv.vline(3, 10, 25, c("coolwhite", 3))
    cv.vline(12, 10, 25, c("coolwhite", 2))
    cv.rect(2, 9, 13, 11, c("coolwhite", 4))
    cv.hline(3, 12, 9, c("coolwhite", 5))
    cv.hline(2, 13, 11, c("coolwhite", 1))
    cv.vline(2, 9, 11, c("coolwhite", 1))
    cv.vline(13, 9, 11, c("coolwhite", 0))

    # 1) Left Tool: Natural Wooden Broom w/ Corn-Straw Bristles (x=2..6, y=2..28)
    # Wooden handle stick (x=4..5, y=2..21)
    cv.set(4, 2, c("cedar", 6))
    cv.set(5, 2, c("wood", 2))
    cv.vline(4, 3, 21, c("cedar", 5))
    cv.vline(5, 3, 21, c("wood", 3))
    cv.set(4, 10, c("kuro", 2))  # rubber clamp slot
    # Stitched red binding collar (y=21..22)
    cv.rect(3, 21, 5, 22, c("red", 3))
    cv.set(3, 21, c("red", 4))
    # Flared straw broom head (x=2..6, y=23..28)
    cv.rect(2, 23, 6, 27, c("straw", 4))
    cv.vline(2, 23, 27, c("straw", 1))
    cv.vline(3, 23, 27, c("straw", 5))
    cv.vline(5, 24, 27, c("straw", 2))  # bristle texture groove
    cv.vline(6, 23, 27, c("straw", 1))
    cv.hline(3, 5, 24, c("red", 3))     # broom stitching twine!
    cv.hline(2, 6, 28, c("straw", 0))

    # 2) Center Tool: Upright Long-Handle Dustpan (x=6..9, y=6..27)
    cv.rect(7, 6, 8, 7, c("kuro", 3))   # top handle grip
    cv.vline(7, 8, 19, c("steel", 5))
    cv.vline(8, 8, 19, c("steel", 2))
    # Upright folded-up dustpan scoop (x=6..9, y=20..27)
    cv.rect(6, 20, 9, 27, c("kuro", 3))
    cv.vline(6, 20, 27, c("kuro", 4))
    cv.vline(9, 20, 27, c("kuro", 1))
    cv.hline(6, 9, 20, c("steel", 5))   # rubber dustpan lip edge!
    cv.rect(7, 22, 8, 26, c("kuro", 2))

    # 3) Right Tool: Microfiber Flat Mop (x=8..13, y=1..29)
    # Mint-teal top handle grip (y=1..4)
    cv.vline(10, 1, 4, c("teal", 4))
    cv.vline(11, 1, 4, c("teal", 2))
    cv.set(10, 1, c("teal", 5))
    # Brushed steel mop pole (x=10..11, y=5..24)
    cv.vline(10, 5, 24, c("steel", 6))
    cv.vline(11, 5, 24, c("steel", 3))
    cv.set(10, 10, c("kuro", 2))        # gripper clip
    # 3/4 Flat Microfiber Mop Head Pad at base (x=8..13, y=25..29)
    cv.rect(8, 25, 13, 27, c("teal", 4))
    cv.hline(9, 12, 25, c("teal", 5))
    cv.set(10, 25, c("steel", 5))       # swivel universal joint
    # Fluffy white/cyan microfiber pad border (y=28..29)
    cv.hline(8, 13, 28, c("white", 6))
    cv.set(8, 27, c("white", 5))
    cv.set(13, 27, c("teal", 2))
    cv.hline(8, 13, 29, c("teal", 1))

    # 4) Hanging Fluffy Yellow Feather Duster on right hook (x=12..15, y=10..19)
    cv.set(13, 10, c("coolwhite", 5))   # side hook
    cv.vline(13, 11, 12, c("white", 5))
    # Clustered fluffy yellow/amber duster plume (x=12..14, y=13..19)
    cv.rect(12, 13, 14, 18, c("yellow", 4))
    cv.vline(12, 13, 17, c("yellow", 5))
    cv.set(13, 14, c("yellow", 5))
    cv.set(14, 14, c("orange", 4))
    cv.set(13, 16, c("orange", 4))
    cv.vline(14, 15, 18, c("yellow", 2))
    cv.set(15, 15, c("yellow", 3))
    cv.set(15, 16, c("yellow", 1))
    cv.hline(12, 14, 19, c("yellow", 1))

    return cv.save("mo2k-c02-broom-mop-stand")


# ---------------------------------------------------------------------------
# 7. mo2k-c02-mop-bucket-wringer (1x1 -> 16x16, Form Class A)
# Two-tone blue-and-white spin mop bucket with vertical mop handle resting
# in wringer basket
# ---------------------------------------------------------------------------
def gen_mop_bucket_wringer():
    cv = Canvas(16, 16)

    # Grounded cast shadow (y=14..15)
    cv.hline(3, 14, 15, c("pavement", 1))
    cv.hline(13, 14, 14, c("pavement", 1))

    # Dual-oval spin-mop bucket: Top 3/4 Elliptical Plane (x=1..14, y=5..9, 5px deep!)
    cv.hline(3, 12, 5, c("blue", 1))
    cv.rect(2, 6, 13, 8, c("coolwhite", 4))
    cv.vline(1, 6, 8, c("blue", 1))
    cv.vline(14, 6, 8, c("blue", 0))

    # Left Basin Cavity: shimmering blue rinse water (x=2..7, y=6..8)
    cv.rect(2, 6, 7, 8, c("glass", 3))
    cv.hline(3, 6, 6, c("glass", 2))
    cv.hline(3, 6, 7, c("glass", 4))
    cv.set(4, 7, c("glass", 6))  # bright water glint!
    cv.set(2, 6, c("blue", 4))

    # Right Spin-Wringer Basket + Fluffy White Mop Head (x=8..13, y=5..8)
    cv.rect(8, 6, 13, 8, c("coolwhite", 3))
    # Fluffy white microfiber mop strands splayed in wringer
    cv.rect(8, 5, 12, 8, c("white", 5))
    cv.set(9, 5, c("white", 6))
    cv.set(8, 7, c("white", 6))
    cv.set(11, 7, c("coolwhite", 3))
    cv.set(12, 6, c("white", 4))
    cv.set(13, 7, c("coolwhite", 2))
    # Teal rotary mop head disc center (x=10..11, y=6)
    cv.set(10, 6, c("teal", 4))
    cv.set(11, 6, c("teal", 2))

    # Front rim of dual-oval bucket (y=9)
    cv.hline(2, 7, 9, c("blue", 5))
    cv.hline(8, 13, 9, c("coolwhite", 5))
    cv.set(1, 8, c("blue", 4))
    cv.set(14, 8, c("coolwhite", 3))

    # Vertical Cobalt-Blue Bucket Lower Body (x=2..13, y=10..14)
    for y in range(10, 14):
        cv.set(1, y, c("blue", 0)) if y <= 11 else None
        cv.set(2, y, c("blue", 0) if y >= 12 else c("blue", 4))
        cv.set(3, y, c("blue", 4))
        cv.set(4, y, c("blue", 4))
        cv.set(5, y, c("blue", 3))
        cv.set(6, y, c("blue", 3))
        cv.set(7, y, c("blue", 2))  # subtle figure-8 waist indent shadow!
        cv.set(8, y, c("blue", 3))
        cv.set(9, y, c("blue", 3))
        cv.set(10, y, c("blue", 2))
        cv.set(11, y, c("blue", 2))
        cv.set(12, y, c("blue", 1))
        cv.set(13, y, c("blue", 0) if y >= 12 else c("blue", 1))
        cv.set(14, y, c("blue", 0)) if y <= 11 else None

    # White curved carry bail handle resting along front (y=10..11)
    cv.hline(4, 11, 10, c("coolwhite", 5))
    cv.set(3, 9, c("coolwhite", 4))
    cv.set(12, 9, c("coolwhite", 3))

    # Dark foot-pedal / drain plug accent at bottom center
    cv.rect(7, 12, 8, 13, c("kuro", 2))
    cv.set(7, 12, c("steel", 4))

    # Bucket bottom outline (y=14)
    cv.hline(3, 12, 14, c("blue", 0))

    # Vertical Stainless Mop Handle rising out of wringer (x=10..11, y=0..5)
    cv.vline(10, 2, 5, c("steel", 6))
    cv.vline(11, 2, 5, c("steel", 2))
    # Blue ergonomic grip sleeve at top (y=0..1)
    cv.vline(10, 0, 1, c("blue", 4))
    cv.vline(11, 0, 1, c("blue", 2))

    return cv.save("mo2k-c02-mop-bucket-wringer")


# ---------------------------------------------------------------------------
# 8. mo2k-c02-detergent-shelf (1x2 -> 16x32, Form Class C)
# Slim 3-tier white rolling gap cart packed with blue detergent jugs,
# softener bottles, and laundry pods
# ---------------------------------------------------------------------------
def gen_detergent_shelf():
    cv = Canvas(16, 32)

    # Grounded cast shadow & 4 caster wheels (y=28..31)
    cv.rect(3, 30, 14, 31, c("pavement", 1))
    for wx in (3, 11):
        cv.rect(wx, 29, wx + 1, 30, c("kuro", 2))
        cv.set(wx, 29, c("steel", 4))
        cv.set(wx + 1, 30, c("kuro", 0))

    # Rear top arched push-handle & back frame posts (x=3..12, y=2..27)
    cv.hline(4, 11, 2, c("coolwhite", 4))
    cv.hline(4, 11, 3, c("coolwhite", 1))
    cv.vline(3, 3, 27, c("coolwhite", 2))
    cv.vline(12, 3, 27, c("coolwhite", 1))

    # --- TIER 1 ITEMS (y=3..9) ---
    # Left: Clear laundry pod tub w/ white lid & colorful pods inside (x=4..8, y=4..8)
    cv.hline(4, 8, 4, c("white", 6))      # crisp white lid
    cv.rect(4, 5, 8, 8, c("glass", 5))    # clear jar body
    cv.vline(4, 5, 8, c("glass", 6))
    cv.vline(8, 5, 8, c("glass", 3))
    cv.set(5, 6, c("orange", 4))
    cv.set(6, 7, c("blue", 4))
    cv.set(7, 6, c("green", 4))
    cv.set(5, 8, c("blue", 3))
    cv.set(7, 8, c("orange", 3))
    # Right: Pink stain-remover spray bottle (x=9..11, y=3..8)
    cv.hline(9, 11, 3, c("white", 6))     # trigger spray head
    cv.set(9, 4, c("white", 4))
    cv.vline(10, 4, 5, c("white", 5))
    cv.rect(9, 6, 11, 8, c("pink", 4))
    cv.vline(9, 6, 8, c("pink", 5))
    cv.vline(11, 6, 8, c("pink", 2))

    # Tier 1 Sleek Open Basket Tray (x=3..12, y=9..10 + shadow y=11)
    cv.hline(3, 12, 9, c("coolwhite", 5))
    cv.hline(3, 12, 10, c("coolwhite", 3))
    cv.hline(3, 12, 11, c("coolwhite", 1))

    # --- TIER 2 ITEMS (y=11..17) ---
    # Left: Pastel rose fabric softener bottle (x=4..7, y=12..17)
    cv.rect(5, 12, 6, 12, c("white", 6))
    cv.rect(4, 13, 7, 17, c("pink", 4))
    cv.vline(4, 13, 17, c("pink", 5))
    cv.vline(7, 13, 17, c("pink", 2))
    cv.rect(5, 15, 6, 16, c("white", 6))
    # Right: Mint-teal delicate wash bottle (x=8..11, y=12..17)
    cv.rect(9, 12, 10, 12, c("yellow", 4))
    cv.rect(8, 13, 11, 17, c("teal", 4))
    cv.vline(8, 13, 17, c("teal", 5))
    cv.vline(11, 13, 17, c("teal", 2))
    cv.rect(9, 15, 10, 16, c("white", 5))

    # Tier 2 Sleek Open Basket Tray (x=3..12, y=18..19 + shadow y=20)
    cv.hline(3, 12, 18, c("coolwhite", 5))
    cv.hline(3, 12, 19, c("coolwhite", 3))
    cv.hline(3, 12, 20, c("coolwhite", 1))

    # --- TIER 3 ITEMS (y=19..26) ---
    # Left: Large Heavy Cobalt-Blue Liquid Detergent Jug (x=4..8, y=20..26)
    cv.rect(5, 20, 6, 20, c("red", 4))    # bright red measuring cap
    cv.rect(4, 21, 8, 26, c("blue", 4))
    cv.vline(4, 21, 26, c("blue", 5))
    cv.vline(8, 22, 26, c("blue", 2))
    cv.set(8, 21, c("coolwhite", 1))      # sloped jug shoulder
    cv.set(7, 22, c("pavement", 2))       # molded handle cutout hole!
    cv.set(7, 23, c("pavement", 2))
    cv.rect(5, 23, 6, 25, c("white", 6))  # crisp brand label
    cv.set(5, 24, c("orange", 4))
    # Right: Sunny yellow-orange detergent carton (x=9..11, y=21..26)
    cv.rect(9, 21, 11, 26, c("yellow", 4))
    cv.hline(9, 11, 21, c("yellow", 5))
    cv.hline(9, 11, 23, c("orange", 3))
    cv.vline(11, 21, 26, c("yellow", 2))

    # Tier 3 Bottom White Basket Tray (x=3..12, y=26..28)
    cv.hline(3, 12, 26, c("coolwhite", 5))
    cv.hline(3, 12, 27, c("coolwhite", 3))
    cv.hline(3, 12, 28, c("coolwhite", 0))

    # Slender continuous outer side rails (x=2..3 and x=12..13, y=5..28)
    cv.vline(2, 6, 28, c("coolwhite", 1))
    cv.vline(3, 5, 28, c("coolwhite", 5))
    cv.set(3, 4, c("coolwhite", 3))
    cv.vline(12, 5, 28, c("coolwhite", 3))
    cv.set(12, 4, c("coolwhite", 2))
    cv.vline(13, 6, 28, c("coolwhite", 0))

    return cv.save("mo2k-c02-detergent-shelf")


# ---------------------------------------------------------------------------
# 9. mo2k-c02-step-stool-folding (1x2 -> 16x32, Form Class C)
# Clean white-and-oak 2-step folding household step stool with non-slip
# treads and A-frame depth
# ---------------------------------------------------------------------------
def gen_step_stool_folding():
    cv = Canvas(16, 32)
    sh = c("pavement", 1)
    sh_soft = c("pavement", 2)

    # Grounded A-frame cast shadow linking rear legs (y=26) to front legs (y=30)
    cv.rect(4, 27, 13, 29, sh_soft)
    cv.hline(3, 13, 30, sh)
    cv.hline(4, 13, 31, sh_soft)

    # --- Rear A-Frame Support Legs (inset & grounded higher at y=26..27 for 3/4 depth!) ---
    cv.vline(5, 13, 26, c("coolwhite", 2))
    cv.vline(6, 13, 26, c("coolwhite", 1))
    cv.vline(10, 13, 26, c("coolwhite", 2))
    cv.vline(9, 13, 26, c("coolwhite", 1))
    # Rear horizontal stabilizer cross-brace (y=21) — visible through open frame!
    cv.hline(6, 9, 18, c("coolwhite", 1))
    # Rear dark non-slip rubber feet (y=26..27)
    cv.rect(5, 26, 6, 27, c("kuro", 1))
    cv.rect(9, 26, 10, 27, c("kuro", 1))

    # --- Upper Rounded Safety Arch Handle (x=4..11, y=3..12, hollow center!) ---
    # Warm natural oak top comfort grip (x=5..10, y=3..4)
    cv.hline(5, 10, 2, c("wood", 1))
    cv.hline(5, 10, 3, c("cedar", 6))
    cv.hline(5, 10, 4, c("cedar", 4))
    # Left & right tubular white arch uprights (y=4..12)
    cv.vline(3, 5, 12, c("coolwhite", 1))
    cv.vline(4, 4, 12, c("coolwhite", 5))
    cv.vline(5, 5, 11, c("coolwhite", 2))

    cv.vline(10, 5, 11, c("coolwhite", 3))
    cv.vline(11, 4, 12, c("coolwhite", 4))
    cv.vline(12, 5, 12, c("coolwhite", 0))

    # --- Front Inclined A-Frame Tubular Side Rails (y=12..30) ---
    # Left front rail sloping slightly out to x=2..3
    cv.line(3, 12, 2, 29, c("coolwhite", 1))
    cv.line(4, 12, 3, 29, c("coolwhite", 5))
    cv.line(5, 16, 4, 29, c("coolwhite", 2))
    # Right front rail sloping slightly out to x=12..13
    cv.line(10, 16, 11, 29, c("coolwhite", 2))
    cv.line(11, 12, 12, 29, c("coolwhite", 4))
    cv.line(12, 12, 13, 29, c("coolwhite", 0))

    # Front black non-slip rubber feet shoes (y=29..30)
    cv.rect(2, 29, 4, 30, c("kuro", 2))
    cv.set(2, 29, c("kuro", 4))
    cv.set(4, 30, c("kuro", 0))
    cv.rect(11, 29, 13, 30, c("kuro", 2))
    cv.set(11, 29, c("kuro", 3))
    cv.set(13, 30, c("kuro", 0))

    # --- Upper Warm-Oak Platform Step (x=4..11, y=12..16, 3px top + 1px front edge) ---
    cv.hline(4, 11, 11, c("wood", 1))
    cv.rect(4, 12, 11, 14, c("cedar", 5))
    cv.hline(4, 10, 12, c("cedar", 6))
    # Non-slip tread grooves
    for gx in (5, 7, 9):
        cv.set(gx, 13, c("wood", 3))
        cv.set(gx + 1, 13, c("cedar", 4))
    cv.hline(4, 11, 15, c("cedar", 3))  # 1px oak front lip
    cv.hline(4, 11, 16, c("wood", 1))   # 1px underside shadow
    cv.vline(3, 12, 15, c("wood", 1))
    cv.vline(12, 12, 15, c("wood", 0))

    # --- Lower Projecting Warm-Oak Step (x=3..12, y=20..24, 3px top + 1px front edge) ---
    cv.hline(3, 12, 19, c("wood", 1))
    cv.rect(3, 20, 12, 22, c("cedar", 5))
    cv.hline(3, 11, 20, c("cedar", 6))
    # Non-slip tread grooves
    for gx in (4, 6, 8, 10):
        cv.set(gx, 21, c("wood", 3))
        cv.set(gx + 1, 21, c("cedar", 4))
    cv.hline(3, 12, 23, c("cedar", 3))  # 1px oak front lip
    cv.hline(3, 12, 24, c("wood", 1))   # 1px underside shadow
    cv.vline(2, 20, 23, c("wood", 1))
    cv.vline(13, 20, 23, c("wood", 0))

    return cv.save("mo2k-c02-step-stool-folding")


# ---------------------------------------------------------------------------
# 10. mo2k-c02-utility-broom-cab (2x3 -> 32x48, Form Class A)
# Tall matte-grey utility broom closet with half-open door revealing vacuum,
# shelves, and paper towel rolls
# ---------------------------------------------------------------------------
def gen_utility_broom_cab():
    cv = Canvas(32, 48)
    sh = c("pavement", 1)
    sh_soft = c("pavement", 2)

    # Grounded cast shadow (y=45..47)
    cv.rect(3, 45, 29, 46, sh)
    cv.hline(4, 30, 47, sh_soft)

    # Strict Class A Orthographic Cabinet Body: x=2..27, y=2..45 (vertical sides!)
    # 1) Top 3/4 Horizontal Plane: y=2..8 (7px deep top plane!)
    cv.rect(2, 2, 27, 8, c("steel", 5))
    cv.hline(2, 27, 2, c("steel", 0))
    cv.vline(2, 2, 45, c("steel", 0))
    cv.vline(27, 2, 9, c("steel", 0))
    # Top surface subtle shading (top-left warm light)
    cv.rect(3, 3, 26, 4, c("coolwhite", 3))
    cv.hline(3, 18, 3, c("coolwhite", 4))
    cv.rect(3, 5, 26, 7, c("steel", 5))
    # Crisp 1px front cornice edge (y=8) + 1px dark eave shadow (y=9)
    cv.hline(3, 26, 8, c("coolwhite", 5))
    cv.hline(3, 26, 9, c("steel", 1))

    # 2) Cabinet Base Plinth Kickplate (x=2..27, y=43..45)
    cv.rect(3, 43, 26, 44, c("steel", 2))
    cv.hline(3, 26, 43, c("steel", 1))
    cv.hline(2, 27, 45, c("steel", 0))

    # 3) Left Closed Matte-Grey Cabinet Door (x=3..14, y=10..42)
    cv.rect(3, 10, 14, 42, c("steel", 4))
    cv.vline(3, 10, 42, c("coolwhite", 3))  # left door highlight bevel
    cv.vline(14, 10, 42, c("steel", 2))
    cv.vline(15, 10, 42, c("steel", 0))     # center door split / divider frame
    # Upper recessed shaker panel w/ 3 louver vents (x=5..12, y=12..24)
    cv.box(5, 12, 12, 24, c("steel", 3))
    cv.hline(5, 12, 12, c("steel", 2))
    cv.vline(5, 12, 24, c("steel", 2))
    cv.hline(6, 12, 24, c("steel", 5))
    for ly in (15, 17, 19):
        cv.hline(6, 11, ly, c("steel", 1))
        cv.hline(6, 11, ly + 1, c("steel", 5))
    # Lower recessed shaker panel (x=5..12, y=27..40)
    cv.box(5, 27, 12, 40, c("steel", 3))
    cv.hline(5, 12, 27, c("steel", 2))
    cv.vline(5, 27, 40, c("steel", 2))
    cv.hline(6, 12, 40, c("steel", 5))
    # Brushed chrome vertical bar handle (x=13, y=22..27)
    cv.vline(13, 22, 27, c("coolwhite", 5))
    cv.set(13, 22, c("steel", 6))
    cv.set(13, 28, c("steel", 1))

    # 4) Right Open Closet Interior Compartment (x=16..25, y=10..42)
    cv.rect(16, 10, 25, 42, c("kuro", 1))   # deep shaded closet back wall
    cv.vline(16, 10, 42, c("kuro", 0))      # center divider cast shadow

    # --- Upper Interior Shelf (y=10..18) ---
    # Two upright jumbo white paper towel rolls (x=17..19 and x=20..22, y=12..17)
    for rx in (17, 20):
        cv.rect(rx, 13, rx + 2, 17, c("white", 5))
        cv.vline(rx, 13, 17, c("white", 6))
        cv.vline(rx + 2, 13, 17, c("white", 3))
        cv.hline(rx, rx + 2, 12, c("white", 6))  # elliptical roll top
        cv.set(rx + 1, 12, c("cedar", 3))        # hollow cardboard core!
    # Blue cleaning spray bottle on right of top shelf (x=23..25, y=12..17)
    cv.hline(23, 24, 12, c("yellow", 4))
    cv.rect(23, 14, 25, 17, c("blue", 4))
    cv.vline(23, 13, 17, c("blue", 5))
    # Upper shelf board (y=18)
    cv.hline(16, 25, 18, c("coolwhite", 3))
    cv.hline(16, 25, 19, c("steel", 1))

    # --- Middle Half-Cubby Shelf on Left of Interior (x=16..20, y=20..25) ---
    # Stacked green/yellow sponges & folded coral cleaning cloths
    cv.rect(17, 22, 19, 23, c("green", 4))
    cv.hline(17, 19, 21, c("yellow", 4))
    cv.rect(17, 24, 20, 24, c("pink", 4))
    cv.hline(16, 20, 25, c("coolwhite", 2))
    cv.vline(20, 20, 42, c("kuro", 2))

    # --- Tall Vacuum & Broom Storage Zone (y=20..42) ---
    # Compact red & silver cordless vacuum cleaner (x=17..20, y=27..42)
    cv.vline(18, 27, 36, c("steel", 5))     # chrome vacuum wand
    cv.rect(17, 28, 19, 32, c("red", 3))    # red cyclone handheld body
    cv.vline(17, 28, 31, c("red", 4))
    cv.rect(17, 31, 19, 33, c("glass", 4))  # clear dust cup
    cv.rect(17, 40, 20, 42, c("kuro", 3))   # vacuum floor nozzle at bottom
    cv.hline(17, 20, 40, c("steel", 4))

    # Tall wooden broom standing on right side of closet (x=22..24, y=20..42)
    cv.vline(23, 20, 37, c("cedar", 5))
    cv.vline(24, 20, 37, c("wood", 3))
    cv.hline(22, 24, 38, c("red", 3))       # red broom stitching cap
    cv.rect(22, 39, 25, 42, c("straw", 4))  # golden broom bristles
    cv.vline(22, 39, 42, c("straw", 5))
    cv.vline(24, 39, 42, c("straw", 2))

    # 5) Half-Open Foreshortened Right Cabinet Door Leaf (x=26..29, y=10..46)
    # Right cabinet vertical frame stile at x=26..27, with open door leaf projecting forward!
    cv.vline(26, 10, 44, c("steel", 2))     # cabinet right stile
    cv.vline(27, 2, 45, c("steel", 0))      # continuous outer right vertical frame line
    # Door inner silver hinges
    cv.set(26, 14, c("steel", 6))
    cv.set(26, 38, c("steel", 6))
    # Foreshortened ajar door leaf projecting 2px forward at x=27..29
    cv.rect(27, 11, 28, 45, c("steel", 4))
    cv.vline(29, 11, 45, c("coolwhite", 4))  # crisp leading door thickness edge!
    cv.vline(30, 11, 45, c("steel", 0))      # outer vertical door edge
    # Angled top & bottom edges of open door leaf
    cv.set(27, 10, c("coolwhite", 3))
    cv.hline(28, 29, 10, c("steel", 0))
    cv.set(27, 45, c("steel", 0))
    cv.hline(28, 30, 46, c("steel", 0))
    # Chrome handle on outer face of ajar door
    cv.vline(28, 23, 28, c("coolwhite", 5))
    cv.set(28, 23, c("steel", 6))

    return cv.save("mo2k-c02-utility-broom-cab")


def render_preview_4x(sprites):
    """Render clean 4x visual inspection sheet with dark/mid checker cards."""
    scale = 4
    pad = 16
    cols = 5
    cell_w = 48 * scale + 24
    cell_h = 48 * scale + 28
    rows = (len(sprites) + cols - 1) // cols
    sheet = Image.new(
        "RGBA",
        (pad * 2 + cols * cell_w, pad * 2 + rows * cell_h),
        (36, 38, 48, 255),
    )

    for idx, (name, img) in enumerate(sprites):
        r = idx // cols
        col_i = idx % cols
        ox = pad + col_i * cell_w
        oy = pad + r * cell_h

        # Subtle card backdrop with 16px*4 tile grid
        up = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
        gx = ox + (cell_w - up.width) // 2
        gy = oy + (cell_h - up.height) // 2

        card = Image.new("RGBA", (up.width, up.height), (58, 62, 76, 255))
        cpx = card.load()
        for yy in range(up.height):
            for xx in range(up.width):
                if ((xx // (8 * scale)) + (yy // (8 * scale))) % 2 == 1:
                    cpx[xx, yy] = (66, 70, 86, 255)
        sheet.alpha_composite(card, (gx, gy))
        sheet.alpha_composite(up, (gx, gy))

    sheet.save(PREVIEW_PATH)


def main():
    sprites = [
        ("mo2k-c02-drying-rack-wing", gen_drying_rack_wing()),
        ("mo2k-c02-drying-rack-tower", gen_drying_rack_tower()),
        ("mo2k-c02-laundry-hamper-2bin", gen_laundry_hamper_2bin()),
        ("mo2k-c02-laundry-basket-full", gen_laundry_basket_full()),
        ("mo2k-c02-vac-cordless-stand", gen_vac_cordless_stand()),
        ("mo2k-c02-broom-mop-stand", gen_broom_mop_stand()),
        ("mo2k-c02-mop-bucket-wringer", gen_mop_bucket_wringer()),
        ("mo2k-c02-detergent-shelf", gen_detergent_shelf()),
        ("mo2k-c02-step-stool-folding", gen_step_stool_folding()),
        ("mo2k-c02-utility-broom-cab", gen_utility_broom_cab()),
    ]
    render_preview_4x(sprites)
    print(f"Generated {len(sprites)} sprites into {OUT_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
