#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2,000 Batch c01_b02 (TV & Audio 10 items).

Locked strictly to harness/object-gen-v2/palettes/fable-city.json:
  - palette_violations = 0
  - alpha_violations = 0 (strictly 0 or 255)
  - pure_black_pixels (#000000) = 0
  - Strict 3/4 orthographic view with Form-Class A/B physical depth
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

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


def C(ramp: str, idx: int) -> RGBA:
    return R[ramp][idx]


class Canvas:
    def __init__(self, tiles_w: int, tiles_h: int) -> None:
        self.w = tiles_w * 16
        self.h = tiles_h * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px_access = self.im.load()

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def border_rect(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c01-tv-stand-oak (3x2 = 48x32, Form-Class A)
# Mid-century warm oak lowboard TV console with slatted wood sliding doors,
# deep 6px top, tapered legs
# ---------------------------------------------------------------------------
def gen_tv_stand_oak() -> Path:
    cv = Canvas(3, 2)  # 48x32
    sh_dark = C("asphalt", 0)
    sh_mid = C("pavement", 0)

    # Grounded cast shadow (shifted slightly bottom-right for top-left light)
    cv.rect(4, 29, 45, 30, sh_mid)
    cv.hline(5, 44, 31, sh_dark)
    cv.rect(5, 29, 43, 30, sh_dark)

    # Recessed rear tapered legs (darker, 2px higher)
    for rx in (8, 38):
        cv.rect(rx, 26, rx + 1, 28, C("darkwood", 1))

    # Front tapered oak legs + center support leg
    # Left front leg
    cv.px(5, 27, C("wood", 2)); cv.px(6, 27, C("cedar", 4)); cv.px(7, 27, C("wood", 2))
    cv.px(5, 28, C("wood", 2)); cv.px(6, 28, C("cedar", 5))
    cv.px(4, 29, C("wood", 2)); cv.px(5, 29, C("cedar", 4))
    cv.px(4, 30, C("wood", 1)); cv.px(5, 30, C("wood", 3))
    # Right front leg
    cv.px(40, 27, C("wood", 2)); cv.px(41, 27, C("cedar", 3)); cv.px(42, 27, C("wood", 1))
    cv.px(41, 28, C("cedar", 3)); cv.px(42, 28, C("wood", 1))
    cv.px(42, 29, C("cedar", 3)); cv.px(43, 29, C("wood", 1))
    cv.px(42, 30, C("wood", 2)); cv.px(43, 30, C("wood", 1))
    # Center support foot
    cv.rect(23, 27, 24, 29, C("wood", 2))
    cv.vline(23, 27, 28, C("cedar", 3))

    # Strict vertical cabinet outer silhouette: x=2..45, y=6..26
    # Deep 6px 3/4 Top Plane: y=6..11 + y=12 front edge + y=13 eave shadow
    cv.hline(3, 44, 6, C("wood", 1))
    cv.px(2, 7, C("wood", 1)); cv.px(45, 7, C("wood", 1))
    cv.rect(3, 7, 44, 11, C("cedar", 5))
    # Top-left warm sunlit wash & subtle wood grain planks on 6px top
    cv.rect(3, 7, 22, 9, C("cedar", 6))
    cv.hline(8, 19, 8, C("cedar", 5))
    cv.hline(25, 39, 8, C("cedar", 4))
    cv.hline(6, 16, 10, C("cedar", 4))
    cv.hline(28, 42, 10, C("cedar", 4))
    cv.hline(18, 28, 11, C("cedar", 6))
    # Strict vertical left/right outer borders
    cv.vline(2, 7, 25, C("wood", 1))
    cv.vline(45, 7, 25, C("wood", 0))

    # 1px crisp front edge highlight (y=12) + 1px eave shadow (y=13)
    cv.hline(3, 34, 12, C("cedar", 6))
    cv.hline(35, 44, 12, C("cedar", 5))
    cv.hline(3, 44, 13, C("wood", 1))

    # Subtle low-profile decor on the oak top (keeps 6px top unmistakably clear)
    # Left: sleek matte-black TV remote
    cv.rect(7, 8, 11, 9, C("kuro", 1))
    cv.px(8, 8, C("red", 4))
    cv.px(9, 8, C("kuro", 4)); cv.px(10, 8, C("kuro", 3))
    cv.hline(8, 12, 10, C("cedar", 3))  # subtle contact shadow
    # Back-right: small ceramic reed diffuser vase
    cv.px(38, 4, C("wood", 3)); cv.px(40, 4, C("wood", 2))
    cv.px(39, 5, C("wood", 3)); cv.px(40, 5, C("wood", 2))
    cv.rect(38, 6, 40, 9, C("cream", 5))
    cv.vline(38, 6, 8, C("cream", 6))
    cv.vline(40, 7, 9, C("cream", 3))
    cv.hline(38, 41, 10, C("cedar", 3))

    # Front Cabinet Body (y=14..26)
    cv.vline(3, 14, 25, C("cedar", 5))
    cv.vline(44, 14, 25, C("cedar", 3))
    cv.hline(3, 44, 25, C("cedar", 4))
    cv.hline(2, 45, 26, C("wood", 1))

    # Left slatted sliding door (x=4..17, y=14..24)
    cv.rect(4, 14, 17, 24, C("cedar", 4))
    cv.hline(4, 17, 14, C("wood", 2))  # top track groove
    cv.hline(4, 17, 24, C("wood", 3))  # bottom track
    for sx in range(5, 17, 2):
        cv.vline(sx, 15, 23, C("cedar", 5) if sx < 12 else C("cedar", 4))
        cv.vline(sx + 1, 15, 23, C("wood", 2))
    # Recessed brass/dark finger pull on left door
    cv.vline(15, 18, 20, C("wood", 0))
    cv.px(15, 19, C("yellow", 3))

    # Center open media compartment (x=18..29, y=14..24)
    cv.vline(18, 14, 24, C("wood", 2))
    cv.vline(29, 14, 24, C("cedar", 3))
    cv.rect(19, 14, 28, 24, C("darkwood", 0))
    cv.rect(19, 15, 28, 18, C("darkwood", 1))
    # Mid oak shelf (y=19)
    cv.hline(19, 28, 19, C("cedar", 3))
    cv.hline(19, 28, 20, C("wood", 1))
    # Upper shelf: sleek black set-top streamer box
    cv.rect(20, 16, 27, 18, C("kuro", 2))
    cv.hline(20, 27, 16, C("kuro", 4))
    cv.px(21, 17, C("green", 4))
    cv.px(24, 17, C("teal", 4)); cv.px(25, 17, C("teal", 4))
    # Lower shelf: stacked art book / manual
    cv.hline(20, 26, 22, C("blue", 4))
    cv.hline(20, 26, 23, C("cream", 5))
    cv.hline(20, 27, 24, C("wood", 3))

    # Right slatted sliding door (x=30..43, y=14..24)
    cv.rect(30, 14, 43, 24, C("cedar", 3))
    cv.hline(30, 43, 14, C("wood", 2))
    cv.hline(30, 43, 24, C("wood", 2))
    for sx in range(31, 43, 2):
        cv.vline(sx, 15, 23, C("cedar", 4))
        cv.vline(sx + 1, 15, 23, C("wood", 2))
    # Recessed pull on right door
    cv.vline(32, 18, 20, C("wood", 0))
    cv.px(32, 19, C("yellow", 3))

    return cv.save("mo2k-c01-tv-stand-oak")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-tv-oled-65 (3x3 = 48x48, Form-Class B)
# Low matte-slate media console (deep 6px top + soundbar) topped with a SLIM
# 1-2px thin-bezel 65-inch glowing OLED TV
# ---------------------------------------------------------------------------
def gen_tv_oled_65() -> Path:
    cv = Canvas(3, 3)  # 48x48

    # Grounded shadow
    cv.rect(3, 45, 46, 46, C("pavement", 0))
    cv.rect(4, 45, 45, 47, C("asphalt", 0))

    # Lower Matte-Slate Media Console (x=2..45, y=26..45) — strict vertical outer walls
    cv.hline(3, 44, 26, C("kuro", 0))
    cv.vline(2, 27, 44, C("kuro", 0))
    cv.vline(45, 27, 44, C("kuro", 0))

    # Deep 6px 3/4 Slate Top Surface (y=26..31) + 1px front edge (y=32) + 1px eave (y=33)
    cv.rect(3, 27, 44, 31, C("kuro", 3))
    # Subtle ambient OLED glow reflecting onto center of the 6px slate top
    cv.rect(10, 27, 37, 29, C("kuro", 4))
    cv.hline(15, 32, 27, C("tile", 3))
    # Crisp 1px front edge highlight + 1px eave shadow
    cv.hline(3, 36, 32, C("kuro", 5))
    cv.hline(37, 44, 32, C("kuro", 4))
    cv.hline(3, 44, 33, C("kuro", 0))

    # Front Matte-Slate 3-Door Push Cabinet (y=34..43)
    cv.rect(3, 34, 44, 43, C("kuro", 2))
    # Left door slightly warmer/brighter from top-left light
    cv.rect(3, 34, 16, 42, C("kuro", 3))
    cv.rect(18, 34, 29, 41, C("kuro", 2))
    cv.hline(3, 16, 34, C("kuro", 4))
    cv.hline(18, 29, 34, C("kuro", 3))
    cv.hline(31, 44, 34, C("kuro", 3))
    # Vertical door seams
    cv.vline(17, 34, 43, C("kuro", 0))
    cv.vline(30, 34, 43, C("kuro", 0))
    # Bottom plinth & brushed steel corner feet
    cv.hline(2, 45, 44, C("kuro", 0))
    cv.rect(4, 45, 6, 45, C("steel", 3))
    cv.rect(41, 45, 43, 45, C("steel", 2))

    # Brushed steel center TV pedestal neck on top plane
    cv.rect(21, 25, 26, 27, C("steel", 2))
    cv.hline(22, 25, 26, C("steel", 4))

    # Sleek Dolby Soundbar sitting on the 6px slate top (x=10..37, y=28..30)
    cv.rect(10, 28, 37, 30, C("kuro", 1))
    cv.hline(11, 36, 28, C("kuro", 4))
    cv.hline(10, 37, 30, C("kuro", 0))
    for gx in range(12, 36, 2):
        cv.px(gx, 29, C("kuro", 2))
    cv.px(23, 29, C("glass", 5))  # tiny cyan Dolby status LED

    # Upper 65-inch OLED Flatscreen TV (x=4..43, y=3..25)
    # CRITICAL Class B rule: Physically SLIM 1px thin bezel (NO chunky 5px CRT block!)
    cv.border_rect(4, 3, 43, 25, C("kuro", 0), C("navy", 1))
    # Ultra-thin 1px micro-metallic glint along top bezel edge only (still 1px thin!)
    cv.hline(5, 24, 3, C("kuro", 2))
    cv.px(23, 25, C("kuro", 4))  # tiny center logo/sensor dot on 1px chin

    # Vibrant Glowing 65" Widescreen OLED Cinema Picture (x=5..42, y=4..24 = 38x21)
    # Twilight coastal mountain & golden sunset horizon
    cv.rect(5, 4, 42, 6, C("navy", 2))
    cv.rect(5, 7, 42, 8, C("blue", 2))
    cv.rect(5, 9, 42, 10, C("glass", 4))
    cv.rect(5, 11, 42, 12, C("pink", 3))
    cv.rect(5, 13, 42, 14, C("orange", 4))
    cv.hline(8, 35, 14, C("yellow", 4))

    # Glowing Golden Setting Sun (x=15..20, y=9..14)
    cv.rect(15, 10, 20, 13, C("orange", 4))
    cv.rect(16, 9, 19, 14, C("yellow", 4))
    cv.rect(16, 10, 19, 13, C("yellow", 5))
    cv.rect(17, 11, 18, 12, C("white", 6))

    # Distant clouds illuminated in pink/gold
    cv.hline(8, 13, 8, C("pink", 4))
    cv.hline(25, 34, 9, C("pink", 4))
    cv.hline(28, 38, 11, C("orange", 5))

    # Layered mountain & futuristic coastal skyline silhouette (y=12..16)
    heights = [
        2, 3, 4, 4, 3, 2, 1, 1, 2, 2, 1, 0, 0, 1, 2, 3, 4, 5, 4,
        3, 2, 3, 5, 5, 3, 2, 4, 4, 2, 2, 3, 3, 2, 2, 3, 4, 3, 2,
    ]
    for i, mh in enumerate(heights):
        sx = 5 + i
        if mh > 0:
            cv.vline(sx, 16 - mh + 1, 16, C("navy", 0) if i > 18 else C("navy", 1))
    # Tiny glowing city lights on right peninsula
    for lx, ly, col in [
        (27, 13, C("yellow", 4)), (28, 15, C("glass", 5)), (31, 14, C("orange", 4)),
        (32, 15, C("yellow", 5)), (36, 15, C("glass", 5)), (40, 14, C("yellow", 4)),
    ]:
        cv.px(lx, ly, col)

    # Shimmering twilight ocean & sun-path reflection (y=17..24)
    cv.rect(5, 17, 42, 18, C("blue", 2))
    cv.rect(5, 19, 42, 21, C("navy", 2))
    cv.rect(5, 22, 42, 24, C("navy", 1))
    # Teal coastal shallows & golden sun ripples
    cv.hline(7, 24, 17, C("teal", 3))
    cv.hline(14, 21, 17, C("yellow", 5))
    cv.hline(13, 22, 18, C("orange", 4))
    cv.hline(16, 19, 18, C("yellow", 4))
    cv.hline(15, 20, 19, C("orange", 4))
    cv.hline(14, 19, 20, C("yellow", 4))
    cv.hline(16, 21, 21, C("orange", 3))
    cv.hline(15, 18, 22, C("yellow", 4))
    cv.hline(26, 33, 20, C("blue", 3))
    cv.hline(8, 12, 21, C("blue", 3))

    # Crisp diagonal OLED glass reflection glint in top-left corner
    for d in range(5):
        cv.px(6 + d, 5 + (4 - d), C("glass", 5))
    for d in range(3):
        cv.px(6 + d, 6 + (2 - d), C("glass", 6))

    return cv.save("mo2k-c01-tv-oled-65")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-tv-easel-stand (2x3 = 32x48, Form-Class B)
# Gallery-style thin flatscreen art TV displaying sunset painting on a wooden
# tripod easel stand (Class B slim screen)
# ---------------------------------------------------------------------------
def gen_tv_easel_stand() -> Path:
    cv = Canvas(2, 3)  # 32x48

    # Grounded Tripod Floor Shadow (y=41..47) connecting rear foot to front splayed feet
    cv.rect(13, 41, 18, 43, C("pavement", 0))
    cv.rect(6, 44, 26, 46, C("pavement", 0))
    cv.rect(7, 45, 25, 46, C("asphalt", 0))
    cv.hline(10, 22, 43, C("asphalt", 0))

    # Rear Center Tripod Leg (x=15..16, y=25..41 — recessed higher & darker for 3/4 depth)
    cv.vline(15, 25, 41, C("wood", 2))
    cv.vline(16, 25, 41, C("darkwood", 1))
    # Neat power cable routed along rear leg
    for cy in range(26, 41, 3):
        cv.px(16, cy, C("kuro", 0))

    # Mid-height Easel Utility Shelf (x=9..22, y=33..35 — 3px 3/4 shelf)
    cv.hline(10, 21, 33, C("cedar", 4))
    cv.hline(9, 22, 34, C("cedar", 5))
    cv.hline(9, 22, 35, C("wood", 1))
    # Compact matte-black One-Connect box sitting on easel shelf
    cv.rect(12, 31, 19, 33, C("kuro", 1))
    cv.hline(12, 19, 31, C("kuro", 3))
    cv.px(13, 32, C("orange", 4))

    # Front Left & Right Splayed Wooden Easel Legs (y=25..45)
    for step in range(21):  # y = 25..45
        y = 25 + step
        dx = (step * 5) // 20  # splays outward by 5px
        lx = 10 - dx
        rx = 21 + dx
        # Left leg (3px cylinder: dark outline, warm lit oak, mid shade)
        cv.px(lx - 1, y, C("wood", 1))
        cv.px(lx, y, C("cedar", 5))
        cv.px(lx + 1, y, C("wood", 3))
        # Right leg
        cv.px(rx - 1, y, C("wood", 3))
        cv.px(rx, y, C("cedar", 4))
        cv.px(rx + 1, y, C("wood", 1))
    # Non-slip rubber foot caps at y=45
    cv.hline(4, 6, 45, C("kuro", 1))
    cv.hline(25, 27, 45, C("kuro", 1))

    # Upper Easel Support Crossbar Ledge (x=5..26, y=24..25)
    cv.hline(4, 27, 24, C("cedar", 5))
    cv.hline(5, 26, 25, C("wood", 2))
    # Tiny wooden clamp pegs holding the frame at x=8, 23
    cv.px(8, 23, C("cedar", 6)); cv.px(23, 23, C("cedar", 5))

    # Gallery "The Frame" Flatscreen Art TV (x=3..28, y=4..23)
    # CRITICAL Class B: Slim 2px picture-frame bezel (1px oak + 1px inner dark lip), NO 5px box!
    cv.hline(3, 28, 4, C("cedar", 5))
    cv.hline(3, 28, 23, C("wood", 2))
    cv.vline(3, 4, 23, C("cedar", 5))
    cv.vline(28, 4, 23, C("wood", 1))
    cv.px(3, 4, C("wood", 2)); cv.px(28, 4, C("wood", 2))
    cv.border_rect(4, 5, 27, 22, C("kuro", 0))

    # Crisp 1px Museum Matboard Border (x=5..26, y=6..21)
    cv.border_rect(5, 6, 26, 21, C("cream", 5))
    cv.hline(5, 26, 6, C("white", 5))

    # Sunset Landscape Art Painting inside the Mat (x=6..25, y=7..20 = 20x14)
    cv.rect(6, 7, 25, 8, C("pink", 3))
    cv.rect(6, 9, 25, 10, C("orange", 4))
    cv.rect(6, 11, 25, 13, C("yellow", 4))
    # Glowing Painted Sun Disc
    cv.rect(16, 9, 19, 12, C("yellow", 5))
    cv.rect(17, 10, 18, 11, C("white", 6))
    # Warm terracotta & indigo mountain waves
    m1 = [2, 3, 3, 2, 1, 1, 2, 3, 3, 2, 1, 0, 0, 1, 2, 3, 4, 3, 2, 1]
    for i, h in enumerate(m1):
        if h > 0:
            cv.vline(6 + i, 15 - h + 1, 15, C("maple", 3) if i < 11 else C("navy", 2))
    # Foreground calm twilight lake & warm reflection brushstrokes (y=16..20)
    cv.rect(6, 16, 25, 17, C("orange", 3))
    cv.rect(6, 18, 25, 20, C("navy", 2))
    cv.hline(15, 20, 16, C("yellow", 5))
    cv.hline(14, 20, 17, C("yellow", 4))
    cv.hline(16, 19, 18, C("orange", 4))
    cv.hline(8, 12, 19, C("pink", 3))
    cv.hline(15, 18, 19, C("yellow", 4))

    return cv.save("mo2k-c01-tv-easel-stand")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-turntable-console (2x2 = 32x32, Form-Class B)
# Walnut vinyl record cabinet storing colorful LP spines below, topped with
# open dust-cover turntable spinning a black vinyl
# ---------------------------------------------------------------------------
def gen_turntable_console() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # Grounded Cast Shadow
    cv.rect(4, 29, 29, 30, C("pavement", 0))
    cv.rect(5, 29, 28, 31, C("asphalt", 0))

    # Tapered Walnut Legs (y=28..30) + recessed rear legs
    cv.rect(7, 27, 8, 28, C("darkwood", 1))
    cv.rect(23, 27, 24, 28, C("darkwood", 1))
    cv.px(5, 28, C("wood", 2)); cv.px(6, 28, C("wood", 4))
    cv.px(5, 29, C("wood", 1)); cv.px(6, 29, C("wood", 3))
    cv.px(5, 30, C("darkwood", 1))
    cv.px(25, 28, C("wood", 3)); cv.px(26, 28, C("wood", 1))
    cv.px(25, 29, C("wood", 2)); cv.px(26, 29, C("wood", 1))
    cv.px(26, 30, C("darkwood", 1))

    # Strict Vertical Walnut Cabinet Body (x=3..28, y=8..27)
    cv.hline(4, 27, 8, C("darkwood", 1))
    cv.vline(3, 9, 27, C("darkwood", 1))
    cv.vline(28, 9, 27, C("darkwood", 0))

    # Deep 6px 3/4 Walnut Top Plane (y=8..13) + 1px front edge (y=14) + 1px eave (y=15)
    cv.rect(4, 9, 27, 13, C("wood", 4))
    cv.rect(4, 9, 12, 11, C("wood", 5))
    cv.hline(4, 21, 14, C("wood", 6))
    cv.hline(22, 27, 14, C("wood", 5))
    cv.hline(4, 27, 15, C("darkwood", 0))

    # Open Acrylic Dust-Cover Lid (x=6..25, y=1..6 — slim translucent look!)
    cv.border_rect(6, 1, 25, 6, C("glass", 4), C("glass", 1))
    cv.hline(7, 24, 1, C("glass", 6))
    cv.vline(6, 2, 5, C("glass", 5))
    # Diagonal specular glass reflection streaks on dust cover
    for d in range(4):
        cv.px(9 + d, 5 - d, C("glass", 6))
        cv.px(11 + d, 5 - d, C("glass", 5))
        cv.px(19 + (d % 3), 4 - (d % 3), C("glass", 4))
    # Silver rear dust-cover hinges
    cv.px(8, 6, C("steel", 5)); cv.px(23, 6, C("steel", 5))

    # Turntable Plinth & Spinning Black Vinyl LP on the 6px Walnut Top (x=6..25, y=7..12)
    cv.rect(6, 7, 25, 11, C("steel", 4))
    cv.hline(6, 20, 7, C("steel", 5))
    cv.vline(6, 7, 11, C("steel", 5))
    cv.vline(25, 7, 11, C("steel", 3))
    cv.hline(6, 25, 12, C("kuro", 1))  # 1px plinth front thickness
    cv.hline(7, 25, 13, C("wood", 2))  # contact shadow on walnut top

    # 3/4 Elliptical Black Vinyl Record Platter (x=8..19, y=7..11)
    cv.hline(10, 17, 7, C("kuro", 1))
    cv.rect(8, 8, 19, 10, C("kuro", 0))
    cv.hline(9, 18, 11, C("kuro", 1))
    # Specular vinyl groove arcs
    cv.px(9, 8, C("kuro", 5)); cv.px(10, 8, C("kuro", 4))
    cv.px(17, 10, C("kuro", 5)); cv.px(18, 10, C("kuro", 4))
    # Vibrant red/gold center record label + silver spindle
    cv.rect(12, 9, 15, 9, C("red", 4))
    cv.px(13, 9, C("yellow", 5)); cv.px(14, 9, C("white", 6))
    # Silver S-shaped tonearm on right + warm orange strobe dot on left
    cv.px(22, 7, C("white", 6)); cv.px(23, 8, C("steel", 6))
    cv.px(22, 9, C("white", 6)); cv.px(21, 10, C("steel", 5))
    cv.px(20, 10, C("kuro", 2))  # headshell tracking vinyl edge
    cv.px(7, 11, C("orange", 4))  # glowing orange strobe indicator

    # Lower Walnut Vinyl Cubbies (y=16..27)
    cv.vline(4, 16, 26, C("wood", 4))
    cv.vline(27, 16, 26, C("wood", 3))
    cv.hline(4, 27, 26, C("wood", 4))
    cv.hline(3, 28, 27, C("darkwood", 1))
    # Center vertical walnut divider (x=15..16) with clear recessed shadow gap around it
    cv.vline(15, 16, 25, C("wood", 5))
    cv.vline(16, 16, 25, C("wood", 2))

    # Left & Right Cubby Interiors packed with colorful 12-inch LP record spines!
    cv.rect(5, 16, 14, 25, C("darkwood", 0))
    cv.rect(17, 16, 26, 25, C("darkwood", 0))
    left_spines = [
        ("red", 4, 17), ("cream", 5, 17), ("blue", 4, 18), ("yellow", 4, 17),
        ("teal", 3, 17), ("orange", 4, 18), ("white", 5, 17), ("navy", 4, 17),
        ("pink", 3, 18),
    ]
    for i, (rmp, idx, y_top) in enumerate(left_spines):
        sx = 5 + i  # x=5..13, leaving x=14 darkwood gap beside center walnut divider!
        cv.px(sx, y_top - 1, C(rmp, max(0, idx - 1)))  # 3/4 sleeve top recess
        cv.vline(sx, y_top, 25, C(rmp, idx))

    right_spines = [
        ("teal", 4, 17), ("yellow", 3, 18), ("red", 3, 17), ("white", 4, 17),
        ("blue", 3, 17), ("orange", 3, 18), ("foliage", 4, 17),
    ]
    for i, (rmp, idx, y_top) in enumerate(right_spines):
        sx = 18 + i  # x=18..24, leaving x=17 darkwood gap beside center divider!
        cv.px(sx, y_top - 1, C(rmp, max(0, idx - 1)))
        cv.vline(sx, y_top, 25, C(rmp, idx))
    # Solid 4-connected leaning LP spine at right end (x=25..26)
    cv.vline(25, 18, 22, C("red", 4))
    cv.vline(26, 21, 25, C("red", 3))

    return cv.save("mo2k-c01-turntable-console")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-hifi-tower-spk (1x3 = 16x48, Form-Class A)
# Sleek walnut-and-black floorstanding Hi-Fi tower speaker with dual gold-ring
# drivers and clean 4px+ top
# ---------------------------------------------------------------------------
def gen_hifi_tower_spk() -> Path:
    cv = Canvas(1, 3)  # 16x48

    # Grounded Floor Shadow
    cv.rect(2, 45, 14, 46, C("pavement", 0))
    cv.rect(3, 45, 13, 47, C("asphalt", 0))

    # Outrigger Plinth Base & Brass Isolation Spikes (y=42..45)
    cv.hline(1, 14, 42, C("kuro", 3))
    cv.hline(1, 14, 43, C("kuro", 0))
    cv.px(2, 44, C("yellow", 4)); cv.px(3, 44, C("yellow", 2))
    cv.px(2, 45, C("yellow", 3))
    cv.px(12, 44, C("yellow", 3)); cv.px(13, 44, C("yellow", 2))
    cv.px(13, 45, C("yellow", 2))

    # Strict Vertical Tower Body (x=2..13 = 12px wide centered in 16px)
    # Clean 5px Class A 3/4 Walnut Top Surface (y=4..8) + 1px front edge (y=9) + 1px eave (y=10)
    cv.hline(2, 13, 4, C("darkwood", 1))
    cv.vline(2, 5, 41, C("darkwood", 0))
    cv.vline(13, 5, 41, C("darkwood", 0))
    cv.rect(3, 5, 12, 8, C("wood", 5))
    cv.rect(3, 5, 8, 7, C("cedar", 4))
    cv.hline(4, 9, 6, C("cedar", 5))
    # Crisp 1px front top walnut edge + 1px eave shadow
    cv.hline(3, 9, 9, C("cedar", 5))
    cv.hline(10, 12, 9, C("wood", 5))
    cv.hline(3, 12, 10, C("darkwood", 0))

    # Warm Walnut Side Cheeks (x=3 lit, x=12 shaded) & Matte-Black Front Acoustic Baffle (x=4..11)
    cv.vline(3, 11, 41, C("wood", 5))
    cv.vline(12, 11, 41, C("wood", 3))
    cv.rect(4, 11, 11, 41, C("kuro", 1))
    cv.vline(4, 11, 41, C("kuro", 2))  # subtle left baffle sheen
    cv.hline(3, 12, 41, C("kuro", 0))

    # Top Silk-Dome Tweeter (x=6..9, y=13..16)
    cv.rect(6, 13, 9, 16, C("yellow", 2))
    cv.rect(7, 14, 8, 15, C("kuro", 0))
    cv.px(6, 13, C("kuro", 1)); cv.px(9, 13, C("kuro", 1))
    cv.px(6, 16, C("kuro", 1)); cv.px(9, 16, C("kuro", 1))
    cv.px(7, 14, C("steel", 5))  # dome glint

    # Dual Gold-Ring Drivers (Upper Mid-Woofer y=18..24 & Lower Bass Woofer y=26..32, x=5..10)
    for wy in (18, 26):
        # Gold outer ring (6x7 rounded circle)
        cv.hline(6, 9, wy, C("yellow", 4))
        cv.hline(6, 9, wy + 6, C("orange", 2))
        cv.vline(5, wy + 1, wy + 5, C("yellow", 4))
        cv.vline(10, wy + 1, wy + 5, C("yellow", 2))
        cv.px(5, wy + 5, C("yellow", 3))
        cv.px(10, wy + 1, C("yellow", 3))
        # Dark cone interior (x=6..9, wy+1..wy+5)
        cv.rect(6, wy + 1, 9, wy + 5, C("kuro", 0))
        cv.px(6, wy + 1, C("kuro", 2))  # cone upper-left sheen
        # Gleaming gold/copper center phase plug
        cv.px(7, wy + 3, C("yellow", 5))
        cv.px(8, wy + 3, C("orange", 4))

    # Front Bass-Reflex Port (x=6..9, y=35..38) + Gold Badge (y=40)
    cv.hline(6, 9, 35, C("kuro", 2))
    cv.rect(6, 36, 9, 37, C("ink", 0))
    cv.hline(6, 9, 38, C("kuro", 3))
    cv.px(7, 40, C("yellow", 4)); cv.px(8, 40, C("yellow", 3))

    return cv.save("mo2k-c01-hifi-tower-spk")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-soundbar-sub (2x1 = 32x16, Form-Class A)
# Matte-black Dolby soundbar paired beside a compact cube wireless subwoofer
# with subtle LED indicator
# ---------------------------------------------------------------------------
def gen_soundbar_sub() -> Path:
    cv = Canvas(2, 1)  # 32x16

    # Grounded Cast Shadows under Subwoofer & Soundbar
    cv.rect(3, 14, 12, 15, C("asphalt", 0))
    cv.rect(14, 14, 31, 15, C("asphalt", 0))

    # 1) Compact Cube Wireless Subwoofer (x=2..11, y=2..14 — strict vertical sides!)
    cv.hline(2, 11, 2, C("kuro", 0))
    cv.vline(2, 3, 13, C("kuro", 0))
    cv.vline(11, 3, 13, C("kuro", 0))
    # Class A 4px 3/4 Top Plane (y=2..5) + 1px front edge (y=6) + 1px eave (y=7)
    cv.rect(3, 3, 10, 5, C("kuro", 3))
    cv.rect(3, 3, 7, 4, C("kuro", 4))
    cv.hline(3, 8, 6, C("kuro", 5))
    cv.hline(9, 10, 6, C("kuro", 4))
    cv.hline(3, 10, 7, C("kuro", 0))
    # Front Subwoofer Face (y=8..13) + Round Woofer Cone + Green Wireless LED
    cv.rect(3, 8, 10, 13, C("kuro", 2))
    cv.vline(10, 8, 13, C("kuro", 1))
    cv.hline(2, 11, 14, C("kuro", 0))
    # Rounded circular woofer driver & dust cap
    cv.hline(5, 8, 8, C("kuro", 3))
    cv.rect(4, 9, 9, 12, C("kuro", 0))
    cv.px(4, 9, C("kuro", 2)); cv.px(9, 9, C("kuro", 1))
    cv.px(4, 12, C("kuro", 1)); cv.px(9, 12, C("kuro", 1))
    cv.px(6, 10, C("kuro", 3)); cv.px(7, 10, C("kuro", 2))
    cv.px(6, 11, C("kuro", 2)); cv.px(7, 11, C("ink", 0))
    # Subtle glowing wireless sync LED
    cv.px(3, 8, C("green", 4))

    # 2) Matte-Black Dolby Atmos Soundbar (x=13..30, y=7..14 — strict vertical ends!)
    cv.hline(13, 30, 7, C("kuro", 0))
    cv.vline(13, 8, 13, C("kuro", 0))
    cv.vline(30, 8, 13, C("kuro", 0))
    # Class A 4px 3/4 Top Surface (y=7..10) + 1px metallic front chamfer (y=11)
    cv.rect(14, 8, 29, 10, C("kuro", 3))
    cv.hline(14, 24, 8, C("kuro", 4))
    # Dual upward-firing Dolby Atmos driver grilles on top + center touch icons
    cv.rect(15, 9, 18, 9, C("kuro", 1))
    cv.rect(25, 9, 28, 9, C("kuro", 1))
    cv.px(21, 9, C("kuro", 5)); cv.px(22, 9, C("kuro", 5))
    # Crisp 1px front chamfer edge
    cv.hline(14, 26, 11, C("kuro", 5))
    cv.hline(27, 29, 11, C("kuro", 4))
    # Front Perforated Acoustic Mesh (y=12..13) + Subtle Cyan Status LED
    for sx in range(14, 30):
        cv.px(sx, 12, C("kuro", 1) if sx % 2 == 0 else C("kuro", 0))
        cv.px(sx, 13, C("kuro", 0) if sx % 2 == 0 else C("kuro", 1))
    cv.px(16, 12, C("glass", 5))  # cyan Dolby LED indicator
    cv.hline(13, 30, 14, C("kuro", 0))

    return cv.save("mo2k-c01-soundbar-sub")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-console-gaming-tv (3x3 = 48x48, Form-Class B)
# Modern white-and-wood TV unit with next-gen white vertical game console,
# two controllers on top, slim thin-bezel TV showing RPG UI
# ---------------------------------------------------------------------------
def gen_console_gaming_tv() -> Path:
    cv = Canvas(3, 3)  # 48x48

    # Grounded Cast Shadow
    cv.rect(3, 45, 46, 46, C("pavement", 0))
    cv.rect(4, 45, 45, 47, C("asphalt", 0))

    # Short Oak Legs (y=44..46)
    cv.rect(4, 44, 5, 46, C("cedar", 4))
    cv.vline(4, 44, 46, C("wood", 2))
    cv.rect(42, 44, 43, 46, C("cedar", 3))
    cv.vline(43, 44, 46, C("wood", 1))
    cv.rect(23, 44, 24, 45, C("wood", 2))

    # Lower Modern White-and-Wood TV Unit (x=2..45, y=25..43 — strict vertical outer sides!)
    cv.hline(3, 44, 25, C("wood", 1))
    cv.vline(2, 26, 43, C("wood", 1))
    cv.vline(45, 26, 43, C("wood", 0))

    # Deep 6px 3/4 Warm Oak Top Plane (y=25..30) + 1px front edge (y=31) + 1px eave (y=32)
    cv.rect(3, 26, 44, 30, C("cedar", 5))
    cv.rect(3, 26, 25, 28, C("cedar", 6))
    cv.hline(10, 22, 27, C("cedar", 5))
    cv.hline(26, 36, 29, C("cedar", 4))
    cv.hline(3, 35, 31, C("cedar", 6))
    cv.hline(36, 44, 31, C("cedar", 5))
    cv.hline(3, 44, 32, C("wood", 2))

    # Front Scandinavian White & Oak Cabinet Body (y=33..43)
    cv.vline(3, 33, 42, C("cedar", 5))
    cv.vline(44, 33, 42, C("cedar", 3))
    cv.hline(3, 44, 42, C("cedar", 4))
    cv.hline(2, 45, 43, C("wood", 1))

    # Left Matte-White Cabinet Door (x=4..16, y=33..41)
    cv.rect(4, 33, 16, 41, C("white", 5))
    cv.hline(4, 16, 33, C("white", 6))
    cv.vline(16, 33, 41, C("coolwhite", 2))
    cv.hline(4, 16, 41, C("coolwhite", 3))
    cv.px(14, 37, C("cedar", 4))  # oak door knob

    # Center Open Oak Media Bay holding colorful Console Game Cases (x=17..30, y=33..41)
    cv.vline(17, 33, 41, C("wood", 2))
    cv.vline(30, 33, 41, C("cedar", 4))
    cv.rect(18, 33, 29, 41, C("darkwood", 0))
    cv.hline(18, 29, 37, C("wood", 3))  # mid shelf
    # Upper slot: sleek black HDMI switch / dock
    cv.rect(19, 35, 25, 36, C("kuro", 2))
    cv.px(20, 35, C("blue", 4))
    # Lower slot: PS5 blue & Switch red vertical game cases
    for gx, col in [
        (19, C("blue", 4)), (20, C("blue", 3)), (21, C("white", 5)),
        (22, C("red", 4)), (23, C("red", 3)), (24, C("teal", 4)),
    ]:
        cv.vline(gx, 38, 41, col)

    # Right Matte-White Drawers (x=31..43, y=33..41)
    cv.rect(31, 33, 43, 36, C("coolwhite", 5))
    cv.hline(31, 43, 37, C("coolwhite", 2))
    cv.rect(31, 38, 43, 41, C("coolwhite", 4))
    cv.hline(35, 39, 34, C("coolwhite", 2))  # upper recessed drawer pull
    cv.hline(35, 39, 39, C("coolwhite", 2))  # lower recessed drawer pull

    # Silver TV Stand Pedestal on the 6px Oak Top
    cv.rect(17, 24, 21, 26, C("steel", 3))
    cv.hline(16, 22, 26, C("steel", 4))

    # Two Gamepads/Controllers resting on the 6px Oak Top (x=6..16, y=27..29)
    # Controller 1: DualSense White
    cv.rect(6, 27, 9, 28, C("white", 6))
    cv.px(6, 29, C("white", 5)); cv.px(9, 29, C("white", 5))
    cv.px(7, 28, C("kuro", 1)); cv.px(8, 28, C("kuro", 1))
    cv.hline(7, 10, 30, C("cedar", 3))
    # Controller 2: Neon Red/Cyan
    cv.rect(12, 27, 15, 28, C("kuro", 2))
    cv.px(12, 27, C("red", 4)); cv.px(12, 28, C("red", 3))
    cv.px(15, 27, C("teal", 4)); cv.px(15, 28, C("teal", 3))
    cv.hline(13, 16, 30, C("cedar", 3))

    # Upper Slim Thin-Bezel Gaming TV (x=3..35, y=3..23 = 33x21)
    # CRITICAL Class B: Physically SLIM 1px bezel (NO chunky 5px grey block on top!)
    cv.border_rect(3, 3, 35, 23, C("kuro", 0), C("blue", 4))
    cv.hline(4, 20, 3, C("kuro", 2))

    # Pixel JRPG Battle & UI Screen inside Slim TV (x=4..34, y=4..22 = 31x19)
    # Sky + clouds (y=4..9)
    cv.rect(4, 4, 34, 6, C("blue", 4))
    cv.rect(4, 7, 34, 9, C("blue", 5))
    cv.hline(17, 21, 5, C("white", 6))
    cv.hline(16, 22, 6, C("white", 5))
    # Distant fantasy castle tower on horizon right (x=28..32, y=6..9)
    cv.rect(29, 6, 32, 9, C("stone", 4))
    cv.px(29, 5, C("blue", 2)); cv.px(31, 5, C("red", 4))

    # Verdant RPG meadow battlefield (y=10..16)
    cv.rect(4, 10, 34, 12, C("lawn", 4))
    cv.rect(4, 13, 34, 16, C("lawn", 2))
    cv.rect(13, 12, 24, 15, C("cedar", 5))  # dirt battle arena patch

    # Top-left RPG HP/MP Status HUD (x=5..13, y=5..7)
    cv.rect(5, 5, 13, 7, C("navy", 0))
    cv.hline(6, 12, 5, C("red", 4))   # HP bar
    cv.hline(6, 11, 6, C("teal", 4))  # MP bar

    # Tiny RPG Hero Sprite on left (x=9..12, y=10..15)
    cv.rect(10, 10, 11, 11, C("cedar", 6))  # head/hair
    cv.hline(10, 11, 10, C("yellow", 3))
    cv.rect(10, 12, 11, 14, C("blue", 3))   # armor
    cv.vline(9, 12, 14, C("red", 4))        # red cape
    cv.px(12, 11, C("white", 6)); cv.px(13, 10, C("steel", 6))  # raised sword!
    cv.px(10, 15, C("wood", 2)); cv.px(11, 15, C("wood", 2))

    # Tiny Fiery Boss/Monster Sprite on right (x=23..27, y=10..15)
    cv.rect(24, 11, 27, 14, C("red", 3))
    cv.hline(25, 26, 10, C("orange", 4))
    cv.px(24, 12, C("yellow", 5)); cv.px(26, 12, C("yellow", 5))  # glowing eyes
    cv.hline(23, 27, 15, C("red", 2))

    # Classic Bottom RPG Command & Dialogue Box (x=5..33, y=17..21)
    cv.border_rect(5, 17, 33, 21, C("white", 5), C("navy", 1))
    cv.px(7, 18, C("yellow", 4))  # gold selection cursor
    cv.hline(9, 16, 18, C("white", 6))
    cv.hline(9, 15, 20, C("coolwhite", 4))
    cv.vline(18, 18, 20, C("white", 4))
    cv.hline(20, 30, 18, C("yellow", 5))
    cv.hline(20, 28, 20, C("white", 5))

    # Next-Gen White Vertical Game Console (PS5-style, standing on right oak top x=37..43, y=13..29)
    cv.hline(38, 44, 30, C("cedar", 3))  # contact shadow on oak top
    cv.hline(38, 42, 29, C("kuro", 1))   # circular base stand
    # Crisp 3px 3/4 top cap of the vertical console (matching 3/4 room view!)
    cv.hline(37, 43, 13, C("coolwhite", 2))
    cv.rect(37, 14, 43, 15, C("white", 5))
    cv.rect(39, 14, 41, 15, C("kuro", 2))
    cv.hline(37, 38, 15, C("white", 6))
    cv.hline(42, 43, 15, C("coolwhite", 4))
    # Left & right sculpted white wing plates + black glossy center core
    cv.vline(37, 16, 28, C("white", 6))
    cv.vline(38, 16, 28, C("white", 5))
    cv.rect(39, 16, 41, 28, C("kuro", 0))
    cv.vline(42, 16, 28, C("coolwhite", 4))
    cv.vline(43, 16, 28, C("coolwhite", 3))
    # Glowing blue V-LED strips + disc drive line
    cv.vline(39, 16, 21, C("blue", 5))
    cv.vline(41, 16, 21, C("blue", 4))
    cv.vline(42, 22, 26, C("kuro", 2))

    return cv.save("mo2k-c01-console-gaming-tv")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-cd-vinyl-rack (2x3 = 32x48, Form-Class A)
# Tall 4-tier walnut record shelf packed with tilted vinyl sleeves, headphones
# hanging on side hook
# ---------------------------------------------------------------------------
def gen_cd_vinyl_rack() -> Path:
    cv = Canvas(2, 3)  # 32x48

    # Grounded Cast Shadow
    cv.rect(4, 45, 28, 46, C("pavement", 0))
    cv.rect(5, 45, 27, 47, C("asphalt", 0))

    # Strict Vertical Tall Walnut Shelf Body (x=3..25, y=2..45)
    # Follows view34-pairs.png RIGHT bookshelf: deep 6px Class A top surface!
    cv.hline(3, 25, 2, C("darkwood", 1))
    cv.vline(3, 3, 45, C("darkwood", 1))
    cv.vline(25, 3, 45, C("darkwood", 0))

    # Deep 6px Class A 3/4 Walnut Top Surface (y=2..7) + 1px front edge (y=8) + 1px eave (y=9)
    cv.rect(4, 3, 24, 7, C("wood", 4))
    cv.rect(4, 3, 15, 5, C("wood", 5))
    cv.hline(6, 13, 4, C("wood", 6))
    cv.hline(16, 22, 6, C("wood", 3))
    cv.hline(4, 18, 8, C("wood", 6))
    cv.hline(19, 24, 8, C("wood", 5))
    cv.hline(4, 24, 9, C("darkwood", 0))

    # Walnut Left & Right Side Pillars (x=4, x=24) & Base Plinth (y=44..45)
    cv.vline(4, 10, 44, C("wood", 5))
    cv.vline(24, 10, 44, C("wood", 3))
    cv.hline(4, 24, 44, C("wood", 4))
    cv.hline(3, 25, 45, C("darkwood", 0))

    # 4 Shelf Tiers:
    # Tier 1: y=10..16, Shelf: y=17..18
    # Tier 2: y=19..25, Shelf: y=26..27
    # Tier 3: y=28..34, Shelf: y=35..36
    # Tier 4: y=37..43, Base:  y=44..45
    for sy in (17, 26, 35):
        cv.hline(5, 23, sy, C("wood", 5))
        cv.hline(5, 23, sy + 1, C("wood", 2))

    # Fill all 4 cubby interiors with deep darkwood recess
    for ty in (10, 19, 28, 37):
        cv.rect(5, ty, 23, ty + 6, C("darkwood", 0))

    # Tier 1 (y=10..16): Left CD spine row + Right forward-facing iconic album cover art!
    cd_cols = [
        ("white", 5), ("teal", 4), ("red", 4), ("kuro", 3),
        ("yellow", 4), ("blue", 4), ("orange", 4), ("cream", 5),
    ]
    for i, (rmp, idx) in enumerate(cd_cols):
        cv.vline(5 + i, 12, 16, C(rmp, idx))
        cv.px(5 + i, 11, C(rmp, max(0, idx - 1)))
    # Forward-facing LP jacket cover (x=15..22, y=10..16): dark navy prism/sunset cover
    cv.rect(15, 10, 22, 16, C("navy", 1))
    cv.border_rect(15, 10, 22, 16, C("navy", 3))
    cv.px(18, 12, C("white", 6))
    cv.px(17, 13, C("yellow", 4)); cv.px(18, 13, C("orange", 4)); cv.px(19, 13, C("pink", 4))
    cv.hline(16, 21, 14, C("teal", 4))

    # Helper to draw 4-connected solid tilted leaning 12" vinyl sleeves (no dotted diagonal gaps!)
    def draw_tilted_sleeve(x_top: int, y0: int, rmp: str, idx: int) -> None:
        bright = C(rmp, idx)
        shade = C(rmp, max(0, idx - 1))
        cv.px(x_top, y0, shade)
        cv.px(x_top, y0 + 1, bright); cv.px(x_top + 1, y0 + 1, shade)
        cv.px(x_top + 1, y0 + 2, bright)
        cv.px(x_top + 1, y0 + 3, bright); cv.px(x_top + 2, y0 + 3, shade)
        cv.px(x_top + 2, y0 + 4, bright)
        cv.px(x_top + 2, y0 + 5, shade)

    # Tier 2 (y=19..25): Upright pack on left + solid tilted leaning records on right
    t2_upright = [
        ("red", 4), ("cream", 5), ("blue", 3), ("yellow", 4),
        ("kuro", 3), ("teal", 4), ("orange", 4), ("white", 4), ("pink", 3),
    ]
    for i, (rmp, idx) in enumerate(t2_upright):
        cv.px(5 + i, 20, C(rmp, max(0, idx - 1)))
        cv.vline(5 + i, 21, 25, C(rmp, idx))
    draw_tilted_sleeve(15, 20, "yellow", 4)
    draw_tilted_sleeve(17, 20, "red", 4)
    draw_tilted_sleeve(19, 20, "teal", 4)

    # Tier 3 (y=28..34): Center walnut divider (x=14) + tilted & upright sleeves
    cv.vline(14, 28, 34, C("wood", 3))
    for i, (rmp, idx) in enumerate([("blue", 4), ("white", 5), ("orange", 4), ("navy", 3), ("cream", 4)]):
        cv.px(5 + i, 29, C(rmp, max(0, idx - 1)))
        cv.vline(5 + i, 30, 34, C(rmp, idx))
    draw_tilted_sleeve(10, 29, "pink", 4)
    for i, (rmp, idx) in enumerate([("cedar", 5), ("red", 3), ("teal", 3), ("yellow", 4), ("white", 5)]):
        cv.px(15 + i, 29, C(rmp, max(0, idx - 1)))
        cv.vline(15 + i, 30, 34, C(rmp, idx))
    draw_tilted_sleeve(20, 29, "orange", 4)

    # Tier 4 (y=37..43): Dense vinyl archive pack + tilted sleeves
    t4_upright = [
        ("cream", 5), ("navy", 4), ("red", 4), ("yellow", 3), ("teal", 4),
        ("white", 4), ("orange", 3), ("blue", 4), ("foliage", 4), ("pink", 3), ("cedar", 5),
    ]
    for i, (rmp, idx) in enumerate(t4_upright):
        cv.px(5 + i, 38, C(rmp, max(0, idx - 1)))
        cv.vline(5 + i, 39, 43, C(rmp, idx))
    draw_tilted_sleeve(17, 38, "cream", 5)
    draw_tilted_sleeve(19, 38, "blue", 4)

    # Studio Over-Ear Headphones Hanging Snugly on Right Side Hook (x=26..30, y=14..25)
    cv.hline(26, 28, 15, C("yellow", 4))  # brass hook peg mounted on right walnut panel
    # Padded headband arch draped over the brass peg
    cv.hline(26, 28, 14, C("kuro", 3))
    cv.vline(26, 16, 18, C("kuro", 2))
    cv.vline(28, 15, 18, C("kuro", 2))
    cv.vline(29, 15, 18, C("kuro", 0))
    # Silver yoke sliders
    cv.px(26, 19, C("steel", 5)); cv.px(28, 19, C("steel", 5)); cv.px(29, 19, C("steel", 3))
    # Plump cushioned earcups (x=26..30, y=20..23)
    cv.rect(26, 20, 29, 23, C("kuro", 1))
    cv.vline(26, 20, 23, C("kuro", 3))  # soft ear cushion pad resting against shelf
    cv.vline(30, 21, 22, C("kuro", 0))  # rounded outer shell contour
    cv.rect(28, 21, 29, 22, C("yellow", 3))  # gold studio driver accent cap
    # Coiled headphone cord loop below
    cv.px(27, 24, C("kuro", 1)); cv.px(26, 25, C("kuro", 1))

    return cv.save("mo2k-c01-cd-vinyl-rack")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-projector-table (1x2 = 16x32, Form-Class B)
# Compact tripod side table holding a crisp white mini home-cinema projector
# with glowing glass lens
# ---------------------------------------------------------------------------
def gen_projector_table() -> Path:
    cv = Canvas(1, 2)  # 16x32

    # Grounded Tripod Floor Shadow (y=27..31)
    cv.rect(5, 27, 10, 29, C("pavement", 0))
    cv.rect(3, 29, 13, 30, C("pavement", 0))
    cv.rect(4, 29, 12, 31, C("asphalt", 0))

    # Rear Center Tripod Leg (x=7..8, y=18..27 — recessed higher & darker)
    cv.vline(7, 18, 27, C("wood", 2))
    cv.vline(8, 18, 27, C("darkwood", 1))

    # Front Left & Right Splayed Oak Legs (y=18..29)
    for step in range(12):  # y = 18..29
        y = 18 + step
        lx = 4 if step < 6 else 3
        rx = 10 if step < 6 else 11
        cv.px(lx, y, C("wood", 2))
        cv.px(lx + 1, y, C("cedar", 5))
        cv.px(rx, y, C("cedar", 4))
        cv.px(rx + 1, y, C("wood", 1))
    cv.px(3, 29, C("darkwood", 1)); cv.px(12, 29, C("darkwood", 1))

    # Compact 3/4 Elliptical Oak Tabletop (x=2..13, y=11..17)
    cv.hline(4, 11, 11, C("wood", 1))
    cv.hline(3, 12, 12, C("cedar", 5))
    cv.rect(2, 13, 13, 15, C("cedar", 5))
    cv.vline(2, 13, 16, C("wood", 2))
    cv.vline(13, 13, 16, C("wood", 1))
    cv.hline(3, 8, 13, C("cedar", 6))
    # Crisp 1px front tabletop rim + 1px dark oak underside lip
    cv.hline(3, 10, 16, C("cedar", 6))
    cv.hline(11, 12, 16, C("cedar", 4))
    cv.hline(3, 12, 17, C("wood", 1))

    # Contact shadow directly under projector on the oak top
    cv.hline(4, 12, 14, C("cedar", 3))

    # Crisp Matte-White Mini Home-Cinema Projector (x=4..11, y=4..13 = 8x10)
    # 3/4 Top Surface (y=4..7) + 1px bright front top edge (y=8)
    cv.hline(4, 11, 4, C("coolwhite", 1))
    cv.vline(4, 5, 13, C("coolwhite", 2))
    cv.vline(11, 5, 13, C("coolwhite", 1))
    cv.rect(5, 5, 10, 7, C("coolwhite", 4))
    cv.hline(5, 8, 5, C("white", 5))
    cv.px(9, 6, C("kuro", 2))       # top touch power button
    cv.px(6, 6, C("coolwhite", 2))  # subtle top grille dot
    cv.px(7, 6, C("coolwhite", 2))
    cv.hline(5, 10, 8, C("white", 6))  # crisp front top chamfer

    # Projector Front Fascia (x=5..10, y=9..13) with Glowing Glass Cinema Lens!
    cv.rect(5, 9, 10, 12, C("white", 4))
    cv.hline(4, 11, 13, C("coolwhite", 2))
    # Glowing cyan-blue coated optical lens housing (x=5..8, y=9..12)
    cv.rect(5, 9, 8, 12, C("kuro", 0))
    cv.rect(6, 10, 7, 11, C("glass", 5))
    cv.px(6, 10, C("white", 6))  # crisp optical lens sparkle!
    cv.px(7, 11, C("blue", 4))
    # Perforated silver vent beside lens (x=9..10, y=10..12)
    cv.px(9, 10, C("steel", 2)); cv.px(10, 11, C("steel", 2)); cv.px(9, 12, C("steel", 2))

    return cv.save("mo2k-c01-projector-table")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-retro-amp-stack (2x2 = 32x32, Form-Class B)
# Brushed-silver vintage audio receiver with warm glowing VU meters & orange
# vacuum tubes atop a dark walnut rack
# ---------------------------------------------------------------------------
def gen_retro_amp_stack() -> Path:
    cv = Canvas(2, 2)  # 32x32

    # Grounded Cast Shadow
    cv.rect(4, 29, 29, 30, C("pavement", 0))
    cv.rect(5, 29, 28, 31, C("asphalt", 0))

    # Brass & Dark-Walnut Isolation Feet (y=29..30)
    cv.px(5, 29, C("darkwood", 2)); cv.px(6, 29, C("yellow", 3))
    cv.px(5, 30, C("darkwood", 1))
    cv.px(25, 29, C("yellow", 3)); cv.px(26, 29, C("darkwood", 1))
    cv.px(26, 30, C("darkwood", 1))

    # Lower Dark Walnut Audio Rack (x=3..28, y=11..28 — strict vertical outer sides!)
    cv.hline(4, 27, 11, C("darkwood", 0))
    cv.vline(3, 12, 28, C("darkwood", 0))
    cv.vline(28, 12, 28, C("darkwood", 0))

    # Deep 5px 3/4 Dark Walnut Top Plane around/in front of Amp (y=11..15) + front edge (y=16) + eave (y=17)
    cv.rect(4, 12, 27, 15, C("darkwood", 4))
    cv.rect(4, 12, 14, 14, C("darkwood", 5))
    cv.hline(4, 20, 16, C("wood", 5))
    cv.hline(21, 27, 16, C("darkwood", 5))
    cv.hline(4, 27, 17, C("darkwood", 0))

    # Rack Side Walls, Middle Shelf & Bottom Cabinet Doors (y=18..28)
    cv.vline(4, 18, 27, C("darkwood", 5))
    cv.vline(27, 18, 27, C("darkwood", 3))
    cv.hline(3, 28, 28, C("darkwood", 1))

    # Upper Rack Bay (x=5..26, y=18..22): Dark Vintage Graphic Equalizer / Deck
    cv.rect(5, 18, 26, 22, C("kuro", 0))
    cv.rect(6, 19, 25, 21, C("kuro", 1))
    cv.hline(6, 25, 19, C("kuro", 3))
    # Glowing spectrum peak LED bars (green/yellow/red)
    for lx, col in [
        (8, C("green", 4)), (9, C("green", 4)), (10, C("yellow", 4)),
        (11, C("green", 4)), (12, C("yellow", 4)), (13, C("red", 4)), (14, C("green", 4)),
    ]:
        cv.px(lx, 20, col)
    # Brushed silver transport keys & headphone jack
    for kx in range(18, 24, 2):
        cv.px(kx, 20, C("steel", 5))

    # Middle Walnut Shelf Divider (y=23)
    cv.hline(5, 26, 23, C("darkwood", 5))

    # Lower Walnut Double Cabinet Doors (x=5..26, y=24..27)
    cv.rect(5, 24, 15, 27, C("darkwood", 4))
    cv.rect(16, 24, 26, 27, C("darkwood", 3))
    cv.vline(15, 24, 27, C("darkwood", 0))
    cv.px(13, 25, C("yellow", 4))  # left brass pull
    cv.px(17, 25, C("yellow", 4))  # right brass pull

    # Upper Vintage Tube Amplifier & Brushed-Silver Receiver (x=5..26, y=2..14)
    # Contact shadow of amp on walnut top
    cv.hline(5, 26, 15, C("darkwood", 1))

    # Rear Black Power & Output Transformers (x=6..25, y=2..5)
    cv.rect(6, 2, 11, 5, C("kuro", 1))
    cv.hline(6, 11, 2, C("kuro", 3))
    cv.rect(20, 2, 25, 5, C("kuro", 1))
    cv.hline(20, 25, 2, C("kuro", 3))
    cv.rect(13, 2, 18, 5, C("kuro", 1))
    cv.hline(13, 18, 2, C("kuro", 2))

    # 3/4 Amp Chassis Top Deck (x=5..26, y=4..7) with warm amber spill from tubes
    cv.rect(5, 5, 26, 7, C("kuro", 2))
    cv.vline(5, 5, 13, C("wood", 2))   # vintage walnut side cheek left
    cv.vline(26, 5, 13, C("wood", 1))  # vintage walnut side cheek right
    cv.hline(8, 23, 7, C("orange", 1))

    # 4 Glowing Warm-Orange Glass Vacuum Tubes standing on the amp deck (y=3..7)
    for tx in (8, 12, 18, 22):
        cv.px(tx, 3, C("glass", 5)); cv.px(tx + 1, 3, C("steel", 4))  # glass dome tip
        cv.px(tx, 4, C("yellow", 5)); cv.px(tx + 1, 4, C("orange", 4))  # bright filament
        cv.px(tx, 5, C("orange", 4)); cv.px(tx + 1, 5, C("orange", 3))  # warm tube glow
        cv.px(tx, 6, C("red", 3)); cv.px(tx + 1, 6, C("orange", 2))     # lower heater glow
        cv.hline(tx, tx + 1, 7, C("steel", 4))                          # ceramic/metal socket

    # Brushed-Silver Aluminum Vintage Receiver Faceplate (x=6..25, y=8..13) + bottom shadow (y=14)
    cv.hline(6, 25, 8, C("white", 5))  # crisp top machined bevel
    cv.rect(6, 9, 25, 13, C("steel", 5))
    cv.rect(6, 9, 16, 10, C("steel", 6))  # brushed satin sheen
    cv.hline(5, 26, 14, C("kuro", 0))

    # Dual Warm-Glowing Amber Analog VU Meters (x=7..11 & x=13..17, y=9..12)
    for mx in (7, 13):
        cv.rect(mx, 9, mx + 4, 12, C("steel", 2))
        cv.rect(mx + 1, 10, mx + 3, 11, C("yellow", 4))
        cv.px(mx + 1, 10, C("yellow", 5))
        cv.px(mx + 3, 11, C("orange", 4))
        cv.px(mx + 2, 10, C("brick", 2))  # analog VU needle!
        cv.px(mx + 1, 11, C("brick", 2))

    # Machined Silver Rotary Volume Dial, Tone Knobs & Amber Pilot Lamp (x=19..24)
    cv.px(19, 10, C("white", 6)); cv.px(19, 11, C("steel", 2))  # toggle switch
    cv.px(19, 12, C("steel", 3))
    # Big machined silver volume knob (x=21..23, y=9..11)
    cv.rect(21, 9, 23, 11, C("steel", 4))
    cv.px(21, 9, C("white", 6)); cv.px(22, 9, C("steel", 6))
    cv.px(23, 11, C("steel", 2)); cv.px(22, 12, C("steel", 2))
    # Glowing orange pilot jewel lamp
    cv.px(24, 10, C("orange", 4))

    return cv.save("mo2k-c01-retro-amp-stack")


# ---------------------------------------------------------------------------
# Render 4x Labeled QA Preview Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c01-tv-stand-oak", "3x2 Class A", gen_tv_stand_oak),
    ("mo2k-c01-tv-oled-65", "3x3 Class B", gen_tv_oled_65),
    ("mo2k-c01-tv-easel-stand", "2x3 Class B", gen_tv_easel_stand),
    ("mo2k-c01-turntable-console", "2x2 Class B", gen_turntable_console),
    ("mo2k-c01-hifi-tower-spk", "1x3 Class A", gen_hifi_tower_spk),
    ("mo2k-c01-soundbar-sub", "2x1 Class A", gen_soundbar_sub),
    ("mo2k-c01-console-gaming-tv", "3x3 Class B", gen_console_gaming_tv),
    ("mo2k-c01-cd-vinyl-rack", "2x3 Class A", gen_cd_vinyl_rack),
    ("mo2k-c01-projector-table", "1x2 Class B", gen_projector_table),
    ("mo2k-c01-retro-amp-stack", "2x2 Class B", gen_retro_amp_stack),
]


def build_preview_4x(paths: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w, cell_h = 236, 244
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (26, 30, 40, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, tag, path) in enumerate(paths):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(42, 47, 60, 255),
            outline=(76, 86, 106, 255),
        )
        short_id = item_id.replace("mo2k-c01-", "")
        im = Image.open(path).convert("RGBA")
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {short_id}", fill=(238, 242, 250, 255))
        draw.text((x0 + 12, y0 + 25), f"{tag} ({im.width}x{im.height}px)", fill=(156, 176, 210, 255))

        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        sx = x0 + (cell_w - im4.width) // 2
        sy = y0 + 44 + (cell_h - 56 - im4.height) // 2

        # Subtle checkerboard stage behind the 4x sprite to show binary alpha cleanly
        for cy in range(0, im4.height, 8):
            for cx in range(0, im4.width, 8):
                bg = (52, 58, 74, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (46, 52, 66, 255)
                draw.rectangle([sx + cx, sy + cy, min(sx + im4.width - 1, sx + cx + 7), min(sy + im4.height - 1, sy + cy + 7)], fill=bg)
        draw.rectangle([sx - 1, sy - 1, sx + im4.width, sy + im4.height], outline=(90, 102, 126, 255))
        sheet.alpha_composite(im4, (sx, sy))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generated: list[tuple[str, str, Path]] = []
    for item_id, tag, fn in ITEMS_META:
        p = fn()
        generated.append((item_id, tag, p))
    preview = build_preview_4x(generated)
    print(f"Generated {len(generated)} sprites into {PIECES_DIR}")
    print(f"Preview 4x sheet: {preview}")


if __name__ == "__main__":
    main()
